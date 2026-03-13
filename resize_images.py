import cv2
import os

# Input folders
real_frames = "frames/real"
fake_frames = "frames/fake"

# Output folders
real_resized = "resized_images/real"
fake_resized = "resized_images/fake"

os.makedirs(real_resized, exist_ok=True)
os.makedirs(fake_resized, exist_ok=True)

def resize_images(input_folder, output_folder):
    for img in os.listdir(input_folder):
        img_path = os.path.join(input_folder, img)

        image = cv2.imread(img_path)
        if image is None:
            continue

        resized = cv2.resize(image, (224, 224))

        save_path = os.path.join(output_folder, img)
        cv2.imwrite(save_path, resized)

print("Resizing real images...")
resize_images(real_frames, real_resized)

print("Resizing fake images...")
resize_images(fake_frames, fake_resized)

print("Image resizing completed!")