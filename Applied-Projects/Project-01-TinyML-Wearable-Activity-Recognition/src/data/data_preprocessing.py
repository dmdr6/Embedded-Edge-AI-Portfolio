import pandas as pd
import numpy as np
import os

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

# 1. Configuration

DATA_FOLDER = "."

WINDOW_SIZE = 50
OVERLAP = 25

# Sensor columns from your actual CSV files
SENSOR_COLUMNS = [
    'AccX(g)',
    'AccY(g)',
    'AccZ(g)',
    'GyroX(dps)',
    'GyroY(dps)',
    'GyroZ(dps)'
]

# Activity labels
ACTIVITY_FILES = {
    "stationary": 0,
    "stationary2": 0,
    "stationary3": 0,

    "walking": 1,
    "walking2": 1,
    "walking3": 1,

    "running": 2,
    "running2": 2,
    "running3": 2
}

# 2. Extract features

def extract_features(df):

    features = []
    labels = []

    # Get the six sensor measurements
    data = df[SENSOR_COLUMNS].values

    # Get activity label
    target = df['label'].values

    # Move through the data using overlapping windows
    for i in range(
        0,
        len(data) - WINDOW_SIZE + 1,
        OVERLAP
    ):

        window = data[i:i + WINDOW_SIZE]

        # Label at the center of the window
        window_label = target[i + WINDOW_SIZE // 2]

        # Calculate statistical features
        mean_vals = np.mean(window, axis=0)

        std_vals = np.std(window, axis=0)

        rms_vals = np.sqrt(
            np.mean(window ** 2, axis=0)
        )

        # Combine the 18 features
        feature_vector = np.concatenate([
            mean_vals,
            std_vals,
            rms_vals
        ])

        features.append(feature_vector)
        labels.append(window_label)

    return np.array(features), np.array(labels)


# 3. Load CSV Files

def load_dataset(file_list):

    all_features = []
    all_labels = []

    for filename in file_list:

        file_path = os.path.join(
            DATA_FOLDER,
            filename + ".csv"
        )

        print(f"Loading {filename}.csv")

        # Read CSV
        df = pd.read_csv(file_path)

        # Remove spaces from column names
        df.columns = df.columns.astype(str).str.strip()

        # Check required columns
        missing_columns = [
            col for col in SENSOR_COLUMNS
            if col not in df.columns
        ]

        if missing_columns:
            raise ValueError(
                f"Missing columns in {filename}.csv: "
                f"{missing_columns}"
            )

        # Convert sensor data to numeric values
        df[SENSOR_COLUMNS] = df[SENSOR_COLUMNS].apply(
            pd.to_numeric,
            errors='coerce'
        )

        # Remove rows containing invalid sensor values
        df = df.dropna(subset=SENSOR_COLUMNS).reset_index(
            drop=True
        )

        # Assign activity label
        df['label'] = ACTIVITY_FILES[filename]

        # Extract windowed features
        X, y = extract_features(df)

        if len(X) == 0:
            raise ValueError(
                f"Not enough data in {filename}.csv "
                f"to create a {WINDOW_SIZE}-sample window."
            )

        all_features.append(X)
        all_labels.append(y)

        print(f"  Extracted windows: {len(X)}")

    # Combine all CSV files
    X = np.concatenate(all_features, axis=0)

    y = np.concatenate(all_labels, axis=0)

    return X, y


# 4. Split Data into Training and Testing

def prepare_data():

    train_files = []
    test_files = []

    # Split each activity separately
    for label in [0, 1, 2]:

        files = [
            filename
            for filename, file_label in ACTIVITY_FILES.items()
            if file_label == label
        ]

        train_part, test_part = train_test_split(
            files,
            test_size=0.33,
            random_state=42
        )

        train_files.extend(train_part)
        test_files.extend(test_part)

    print("\nTraining files:", train_files)
    print("Testing files:", test_files)

    # Load training and testing datasets
    X_train, y_train = load_dataset(train_files)

    X_test, y_test = load_dataset(test_files)

    # Normalize features
    scaler = StandardScaler()

    X_train = scaler.fit_transform(X_train)

    X_test = scaler.transform(X_test)

    print("\nDATA PREPARATION COMPLETE")

    print("Training features:", X_train.shape)
    print("Testing features:", X_test.shape)

    print("Training labels:", y_train.shape)
    print("Testing labels:", y_test.shape)

    return X_train, X_test, y_train, y_test, scaler


# 5. Test this file directly

if __name__ == "__main__":

    X_train, X_test, y_train, y_test, scaler = prepare_data()

    print("\nFeature extraction successful!")

    print("Number of input features:", X_train.shape[1])

    print("Number of activity classes:", len(np.unique(y_train)))
