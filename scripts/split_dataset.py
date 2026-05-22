import os
import shutil
import random

def split_dataset(
    dataset_dir,
    output_dir="dataset_split",
    train_ratio=0.7,
    val_ratio=0.15,
    test_ratio=0.15,
    seed=42
):
    """
    Split dataset into train/val/test folders.
    dataset_dir/
        ├── Dior_Sauvage/
        ├── Bleu_Chanel/
        ├── Versace_Eros/
        ...
    """

    random.seed(seed)

    # Create output folders
    for split in ["train", "val", "test"]:
        split_path = os.path.join(output_dir, split)
        os.makedirs(split_path, exist_ok=True)

    classes = os.listdir(dataset_dir)

    for cls in classes:
        class_dir = os.path.join(dataset_dir, cls)
        if not os.path.isdir(class_dir):
            continue

        images = [
            f for f in os.listdir(class_dir)
            if f.lower().endswith((".jpg", ".jpeg", ".png"))
        ]

        random.shuffle(images)

        # compute splits
        n = len(images)
        n_train = int(n * train_ratio)
        n_val = int(n * val_ratio)

        train_imgs = images[:n_train]
        val_imgs = images[n_train:n_train+n_val]
        test_imgs = images[n_train+n_val:]

        print(f"Class {cls}: {len(train_imgs)} train, {len(val_imgs)} val, {len(test_imgs)} test")

        # copy files
        for split_name, split_list in zip(
            ["train", "val", "test"],
            [train_imgs, val_imgs, test_imgs]
        ):
            out_dir = os.path.join(output_dir, split_name, cls)
            os.makedirs(out_dir, exist_ok=True)

            for img_name in split_list:
                src = os.path.join(class_dir, img_name)
                dst = os.path.join(out_dir, img_name)
                shutil.copy2(src, dst)

    print("\n✅ Dataset split completed!")
    print(f"Output stored in: {output_dir}")


if __name__ == "__main__":
    # MODIFY THIS PATH ONLY
    DATASET_PATH = "../dataset_parfums"
 # ← ton dossier contenant les parfums

    split_dataset(DATASET_PATH)
