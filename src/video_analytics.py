
import cv2
import os


def process_video(input_path, output_path):

    # Open input video
    cap = cv2.VideoCapture(input_path)

    if not cap.isOpened():
        print("Error: Cannot open input video")
        return

    # Read video properties
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS)

    # Create output directory
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    # Initialize output video
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(
        output_path, fourcc, fps, (width, height)
    )

    frame_count = 0

    while True:
        ret, frame = cap.read()

        if not ret:
            break

        frame_count += 1

        # Add frame counter
        cv2.putText(
            frame,
            f"Frame: {frame_count}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 0),
            2
        )

        writer.write(frame)

    cap.release()
    writer.release()

    print("Video processing completed!")
    print("Total frames:", frame_count)
    print("Output:", output_path)


if __name__ == "__main__":
    process_video(
        "data/videos/input.mp4",
        "outputs/processed_video.mp4"
    )
