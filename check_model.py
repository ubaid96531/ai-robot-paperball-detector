from ultralytics import YOLO
model = YOLO('best_model.pt')
print("Model Classes:", model.names)
