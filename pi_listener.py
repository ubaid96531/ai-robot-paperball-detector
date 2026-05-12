"""
AI Robot Paperball Detector - Raspberry Pi Listener
Author: M.Sameer Saadi
Description: Motor control and sensor management for paperball detection robot
"""

import socket
import RPi.GPIO as GPIO
import time
import threading
import os

IN1 = 17
IN2 = 27
IN3 = 22
IN4 = 23
ENA = 18
ENB = 24
TRIG = 5
ECHO = 6

GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)
GPIO.setup([IN1, IN2, IN3, IN4, ENA, ENB, TRIG], GPIO.OUT)
GPIO.setup(ECHO, GPIO.IN)
GPIO.output(TRIG, GPIO.LOW)
time.sleep(0.5)

pwm_a = GPIO.PWM(ENA, 1000)
pwm_b = GPIO.PWM(ENB, 1000)
pwm_a.start(0)
pwm_b.start(0)

MAP_SIZE = 21
cx, cy = MAP_SIZE // 2, MAP_SIZE // 2
robot_x, robot_y = cx, cy
direction = 0
grid = [['.' for _ in range(MAP_SIZE)] for _ in range(MAP_SIZE)]
grid[robot_y][robot_x] = 'S'

DIR_VECTORS = {0: (0, -1), 1: (1, 0), 2: (0, 1), 3: (-1, 0)}
DIR_SYMBOLS = {0: '^', 1: '>', 2: 'v', 3: '<'}

map_lock = threading.Lock()
exploring = True
obstacle_stop = False
OBSTACLE_DISTANCE_CM = 30

def print_map():
    os.system('clear')
    print("=== ROVER MAP ===")
    with map_lock:
        for row in grid:
            print(' '.join(row))
    print(f"Position: ({robot_x}, {robot_y})  Dir: {['N','E','S','W'][direction]}")
    print("Legend: S=Start  .=Unexplored  *=Visited  R=Rover  X=Paperball Found")

def update_map(x, y, symbol):
    with map_lock:
        if 0 <= x < MAP_SIZE and 0 <= y < MAP_SIZE:
            grid[y][x] = symbol

def motors_stop():
    GPIO.output([IN1, IN2, IN3, IN4], GPIO.LOW)
    pwm_a.ChangeDutyCycle(0)
    pwm_b.ChangeDutyCycle(0)

def move_forward(duration=0.5):
    GPIO.output(IN1, GPIO.HIGH); GPIO.output(IN2, GPIO.LOW)
    GPIO.output(IN3, GPIO.HIGH); GPIO.output(IN4, GPIO.LOW)
    pwm_a.ChangeDutyCycle(60); pwm_b.ChangeDutyCycle(60)
    time.sleep(duration)
    motors_stop()

def spin_420():
    GPIO.output(IN1, GPIO.HIGH); GPIO.output(IN2, GPIO.LOW)
    GPIO.output(IN3, GPIO.LOW);  GPIO.output(IN4, GPIO.HIGH)
    pwm_a.ChangeDutyCycle(70); pwm_b.ChangeDutyCycle(70)
    time.sleep(2.33)
    motors_stop()
    time.sleep(3.0)

def get_distance_cm():
    GPIO.output(TRIG, GPIO.HIGH)
    time.sleep(0.00001)
    GPIO.output(TRIG, GPIO.LOW)

    timeout = time.time() + 0.04
    while GPIO.input(ECHO) == 0:
        if time.time() > timeout:
            return 999
    pulse_start = time.time()

    timeout = time.time() + 0.04
    while GPIO.input(ECHO) == 1:
        if time.time() > timeout:
            return 999
    pulse_end = time.time()

    return round((pulse_end - pulse_start) * 17150, 1)

def ultrasonic_thread():
    global obstacle_stop, exploring
    while True:
        dist = get_distance_cm()
        if dist < OBSTACLE_DISTANCE_CM and exploring:
            obstacle_stop = True
            motors_stop()
            dx, dy = DIR_VECTORS[direction]
            front_x = max(0, min(MAP_SIZE - 1, robot_x + dx))
            front_y = max(0, min(MAP_SIZE - 1, robot_y + dy))
            update_map(front_x, front_y, 'X')
            print_map()
            print(f"[ULTRASONIC] Obstacle at {dist}cm — marked on map, stopping.")
        else:
            obstacle_stop = False
        time.sleep(0.1)


def explore():
    global robot_x, robot_y, exploring

    STEP_INTERVAL = 1.0
    CELLS_PER_STEP = 1

    while True:
        if not exploring or obstacle_stop:
            time.sleep(0.1)
            continue

        move_forward(duration=0.5)

        dx, dy = DIR_VECTORS[direction]
        new_x = robot_x + dx * CELLS_PER_STEP
        new_y = robot_y + dy * CELLS_PER_STEP

        update_map(robot_x, robot_y, '*')

        robot_x = max(0, min(MAP_SIZE - 1, new_x))
        robot_y = max(0, min(MAP_SIZE - 1, new_y))

        update_map(robot_x, robot_y, DIR_SYMBOLS[direction])

        print_map()
        time.sleep(STEP_INTERVAL)

LISTEN_PORT = 5005
REPLY_PORT = 5006

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(('', LISTEN_PORT))
sock.settimeout(0.1)

print(f"Pi Listener ready on port {LISTEN_PORT}...")
print_map()

t = threading.Thread(target=explore, daemon=True)
t.start()
ut = threading.Thread(target=ultrasonic_thread, daemon=True)
ut.start()

last_addr = None

try:
    while True:
        try:
            data, addr = sock.recvfrom(1024)
            last_addr = addr
            message = data.decode()

            if message == "PAPERBALL_DETECTED":
                exploring = False
                motors_stop()
                print("\n*** PAPERBALL DETECTED — Stopping exploration ***")

                update_map(robot_x, robot_y, 'X')
                print_map()

                spin_420()
                print("Spin complete. Resuming exploration.")

                exploring = True
                reply = "SPINNING_DONE"
            else:
                reply = "UNKNOWN_COMMAND"

            sock.sendto(reply.encode(), (addr[0], REPLY_PORT))

        except socket.timeout:
            pass

finally:
    exploring = False
    motors_stop()
    pwm_a.stop()
    pwm_b.stop()
    GPIO.cleanup()
    sock.close()
