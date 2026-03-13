import cv2
import os

# Input folders
real_videos = "Dataset/real_videos"
fake_videos = "Dataset/fake_videos"

# Output folders
real_frames = "frames/real"
fake_frames = "frames/fake"

os.makedirs(real_frames, exist_ok=True)
os.makedirs(fake_frames, exist_ok=True)

def extract(video_folder, output_folder):
    for video in os.listdir(video_folder):
        video_path = os.path.join(video_folder, video)
        cap = cv2.VideoCapture(video_path)

        count = 0
        video_name = os.path.splitext(video)[0]

        while True:
            ret, frame = cap.read()
            if not ret:
                break

            frame_name = f"{video_name}_frame{count}.jpg"
            frame_path = os.path.join(output_folder, frame_name)

            cv2.imwrite(frame_path, frame)
            count += 1

        cap.release()

print("Extracting real frames...")
extract(real_videos, real_frames)

print("Extracting fake frames...")
extract(fake_videos, fake_frames)

print("Frame extraction completed!")