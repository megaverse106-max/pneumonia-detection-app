import os
import numpy as np
from PIL import Image, ImageDraw
from sklearn.model_selection import train_test_split
import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Dropout
from tensorflow.keras.callbacks import EarlyStopping
import random

# Configuration
IMG_SIZE = (224, 224)
BATCH_SIZE = 32
EPOCHS = 15
BASE_DIR = r"C:\Users\Laptop State\OneDrive\Desktop\dataset\chest_xray"
TRAIN_DIR = os.path.join(BASE_DIR, 'train')
TEST_DIR = os.path.join(BASE_DIR, 'test')
MODEL_DIR = 'model'
MODEL_PATH = os.path.join(MODEL_DIR, 'model.h5')

# Create directories
os.makedirs(TRAIN_DIR, exist_ok=True)
os.makedirs(TEST_DIR, exist_ok=True)
os.makedirs(MODEL_DIR, exist_ok=True)

def generate_synthetic_image(class_name, img_size=IMG_SIZE):
    """Generate a synthetic chest X-ray like image with patterns for Pneumonia vs Normal."""
    width, height = img_size
    # Create a random grayscale background (simulating X-ray)
    img_array = np.random.randint(40, 180, (height, width, 3), dtype=np.uint8)
    
    if class_name == 'PNEUMONIA':
        # Add a bright irregular blob (simulating opacity/infection)
        img = Image.fromarray(img_array)
        draw = ImageDraw.Draw(img)
        # Random position and size for the blob
        center_x = random.randint(width//3, 2*width//3)
        center_y = random.randint(height//3, 2*height//3)
        radius_x = random.randint(30, 70)
        radius_y = random.randint(30, 70)
        # Draw a bright white/yellowish ellipse
        draw.ellipse(
            (center_x - radius_x, center_y - radius_y, center_x + radius_x, center_y + radius_y),
            fill=(255, 255, 255)
        )
        # Add some smaller spots
        for _ in range(random.randint(1, 3)):
            sx = random.randint(center_x - radius_x, center_x + radius_x)
            sy = random.randint(center_y - radius_y, center_y + radius_y)
            sr = random.randint(5, 15)
            draw.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(250, 250, 250))
        img_array = np.array(img)
    else:  # NORMAL
        # Just add subtle texture
        img = Image.fromarray(img_array)
        draw = ImageDraw.Draw(img)
        # Add some fine lines/vessels
        for _ in range(random.randint(3, 8)):
            x1 = random.randint(0, width)
            y1 = random.randint(0, height)
            x2 = random.randint(x1-30, x1+30)
            y2 = random.randint(y1-30, y1+30)
            draw.line((x1, y1, x2, y2), fill=(150, 150, 150), width=2)
        img_array = np.array(img)
    
    return img_array

def create_synthetic_dataset(num_train_per_class=800, num_test_per_class=200):
    """Generate synthetic dataset with train/test split."""
    classes = ['NORMAL', 'PNEUMONIA']
    
    for class_name in classes:
        # Create class subdirectories
        train_class_dir = os.path.join(TRAIN_DIR, class_name)
        test_class_dir = os.path.join(TEST_DIR, class_name)
        os.makedirs(train_class_dir, exist_ok=True)
        os.makedirs(test_class_dir, exist_ok=True)
        
        # Generate training images
        print(f"Generating {num_train_per_class} training images for {class_name}...")
        for i in range(num_train_per_class):
            img_array = generate_synthetic_image(class_name)
            img = Image.fromarray(img_array)
            img.save(os.path.join(train_class_dir, f'{class_name}_{i}.jpg'))
        
        # Generate test images
        print(f"Generating {num_test_per_class} test images for {class_name}...")
        for i in range(num_test_per_class):
            img_array = generate_synthetic_image(class_name)
            img = Image.fromarray(img_array)
            img.save(os.path.join(test_class_dir, f'{class_name}_{i}.jpg'))
    
    print("Synthetic dataset generation complete!")

def build_cnn_model(input_shape=(224, 224, 3)):
    """Build a CNN model for binary classification."""
    model = Sequential([
        Conv2D(32, (3, 3), activation='relu', input_shape=input_shape),
        MaxPooling2D(2, 2),
        Conv2D(64, (3, 3), activation='relu'),
        MaxPooling2D(2, 2),
        Conv2D(128, (3, 3), activation='relu'),
        MaxPooling2D(2, 2),
        Flatten(),
        Dense(128, activation='relu'),
        Dropout(0.5),
        Dense(1, activation='sigmoid')
    ])
    model.compile(optimizer='adam',
                  loss='binary_crossentropy',
                  metrics=['accuracy'])
    return model

def train_model():
    """Train the CNN model using the generated dataset."""
    # Check if dataset exists, if not generate it
    if not os.path.exists(os.path.join(TRAIN_DIR, 'NORMAL')):
        print("Synthetic dataset not found. Generating...")
        create_synthetic_dataset()
    
    # Data augmentation for training
    train_datagen = ImageDataGenerator(
        rescale=1./255,
        rotation_range=20,
        width_shift_range=0.2,
        height_shift_range=0.2,
        shear_range=0.2,
        zoom_range=0.2,
        horizontal_flip=True,
        fill_mode='nearest'
    )
    
    # Only rescaling for validation/test
    test_datagen = ImageDataGenerator(rescale=1./255)
    
    train_generator = train_datagen.flow_from_directory(
        TRAIN_DIR,
        target_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        class_mode='binary',
        shuffle=True
    )
    
    test_generator = test_datagen.flow_from_directory(
        TEST_DIR,
        target_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        class_mode='binary',
        shuffle=False
    )
    
    model = build_cnn_model()
    model.summary()
    
    # Early stopping to avoid overfitting
    early_stop = EarlyStopping(monitor='val_loss', patience=3, restore_best_weights=True)
    
    print("Starting training...")
    history = model.fit(
        train_generator,
        steps_per_epoch=train_generator.samples // BATCH_SIZE,
        epochs=EPOCHS,
        validation_data=test_generator,
        validation_steps=test_generator.samples // BATCH_SIZE,
        callbacks=[early_stop]
    )
    
    # Save the model
    model.save(MODEL_PATH)
    print(f"Model saved to {MODEL_PATH}")
    
    # Evaluate
    loss, acc = model.evaluate(test_generator)
    print(f"Test Accuracy: {acc:.4f}")
    return model

if __name__ == "__main__":
    train_model()