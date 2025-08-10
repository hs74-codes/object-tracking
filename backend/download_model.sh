#!/usr/bin/env bash
mkdir -p models
cd models
if [ ! -f yolov8n.pt ]; then
  echo "Downloading yolov8n.pt..."
  wget -q --show-progress https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt
else
  echo "yolov8n.pt already exists."
fi
