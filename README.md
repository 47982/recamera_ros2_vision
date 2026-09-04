# reCamera ROS 2 Vision Demo

[中文](README-CN.md)

This project demonstrates how to integrate YOLO11n object detection results produced on reCamera into ROS 2. It also provides a terminal monitor and an OpenCV viewer for quickly validating detection results.

## Overview

YOLO11n inference runs on reCamera. The ROS 2 node receives detection results from reCamera over WebSocket and converts the object classes, confidence scores, and bounding boxes into standard `vision_msgs/msg/Detection2DArray` messages that other ROS 2 nodes can subscribe to directly.

For demonstration and debugging, the project also publishes the JPEG images output by reCamera as `sensor_msgs/msg/CompressedImage` messages and provides:

- **Detection Monitor**: Displays object classes, confidence scores, bounding boxes, and other key detection information in the terminal.
- **OpenCV Viewer**: Displays the camera image, bounding boxes, class names, and confidence scores together.

<p align="center">
  <img src="docs/ros2-demo-viewer-monitor.png" width="900" alt="OpenCV Viewer and Detection Monitor running on Ubuntu">
</p>

## Architecture

```text
reCamera
Camera → YOLO11n
          │
          │ WebSocket
          ▼
   recamera_vision_node
          │
          ├── /recamera/detections
          │   vision_msgs/msg/Detection2DArray
          │         │
          │         ├── Other ROS 2 Nodes
          │         ├── Detection Monitor
          │         └──────────────────────────┐
          │                                    │
          └── /recamera/image/compressed       │
              sensor_msgs/msg/CompressedImage ─┴── OpenCV Viewer
```

reCamera handles image capture and YOLO11n inference. This project converts the device-side detection results into standard ROS 2 messages and provides terminal monitoring and image visualization tools.

## Prerequisites

### ROS 2 Host

This project was developed and tested in the following environment:

- Ubuntu 22.04
- ROS 2 Humble

The host also needs:

- `colcon` for building the ROS 2 workspace
- `rosdep` for installing ROS 2 package dependencies
- Network access to reCamera
- A graphical desktop environment (required only by the OpenCV Viewer)

### reCamera

This project was developed and tested with **reCamera Gimbal**.

Before running the demo, make sure that:

- reCamera has completed its basic setup and is connected to the network.
- The `YOLO11n Detection` example is running normally on the device.
- The ROS 2 host can reach reCamera over the network.

> This project has currently been verified only with reCamera Gimbal. Other reCamera devices may theoretically use the same integration if they provide the same YOLO11n Detection example and WebSocket data interface, but they have not been tested.

## 1. Configure reCamera

This project uses the `YOLO11n Detection` example running on reCamera Gimbal as the device-side detection application. Before running the ROS 2 application, configure the reCamera network and confirm that the Gimbal Dashboard example flow is present in the device workspace.

### 1.1 Connect the Device and Configure the Network

Connect reCamera to the computer with a USB Type-C cable, then open the following address in a browser:

```text
http://192.168.42.1
```

> If the device is being used for the first time or has been restored to its factory-default state, the default username and password are both `recamera`.

After entering the Gimbal preview dashboard, click `Network` in the left sidebar to open the network settings.

<p align="center">
  <img src="docs/recamera-dashboard-network-settings.png" width="700" alt="Open the network settings from the Gimbal preview dashboard">
</p>

Select the wireless network that reCamera should connect to and enter its password.

<p align="center">
  <img src="docs/recamera-wifi-selection.png" width="700" alt="Select the Wi-Fi network for reCamera">
</p>

After the connection succeeds, click the connected Wi-Fi network to view the local network IP address assigned to the device.

<p align="center">
  <img src="docs/recamera-local-ip-address.png" width="700" alt="View the local network IP address of reCamera">
</p>

For example, the device IP address shown above is:

```text
192.168.14.54
```

Use this IP address when deploying the example application and starting the ROS 2 node later.

### 1.2 Access reCamera Using Its Local Network IP

Open the device IP address obtained above in a browser. For example:

```text
http://192.168.14.54
```

If the reCamera page opens normally, the computer can reach the device over the local network.

<p align="center">
  <img src="docs/recamera-local-network-access.png" width="700" alt="Access reCamera using its local network IP address">
</p>

Next, open the reCamera Node-RED workspace:

```text
http://<RECAMERA_IP>/#/workspace
```

If the Gimbal Dashboard example flow is already present in the workspace, the interface will look similar to the following image:

<p align="center">
  <img src="docs/recamera-workspace-gimbal-dashboard-flow.png" width="700" alt="Check whether the example application is present in the workspace">
</p>

Check whether the Gimbal Dashboard example flow is already present:

- If the Gimbal Dashboard example flow exists, skip section 1.3 and continue directly to section 1.4 to verify it.
- If the example flow does not exist, continue with section 1.3 and deploy it from SenseCraft AI.

### 1.3 Deploy the Example Application from SenseCraft AI

> Complete this section only when the Gimbal Dashboard example flow is not already present in the device workspace.

Open the [SenseCraft AI Applications page](https://sensecraft.seeed.cc/ai/application/), sign in, and find the “reCamera Gimbal Dashboard” example in the application store.

<p align="center">
  <img src="docs/sensecraft-gimbal-dashboard-example.png" width="700" alt="Find the reCamera Gimbal Dashboard example in SenseCraft AI">
</p>

Open the example application page and enter the reCamera IP address obtained earlier under the network deployment method. For example:

```text
192.168.14.54
```

<p align="center">
  <img src="docs/sensecraft-network-deployment.png" width="700" alt="Enter the reCamera IP address and select network deployment">
</p>

Click “Option 2: Deploy via Internet”. After deployment completes, the browser opens the reCamera Node-RED workspace.

### 1.4 Verify the Example Application

In the Node-RED workspace, confirm that the Gimbal Dashboard example flow is present and that the `camera` and `model` nodes show `running`. The interface should look similar to the following image:

<p align="center">
  <img src="docs/recamera-workspace-dashboard-button.png" width="700" alt="Gimbal Dashboard example flow in the Node-RED workspace">
</p>

Click `Dashboard` in the upper-right corner to open the Gimbal preview page.

<p align="center">
  <img src="docs/recamera-dashboard-detection-preview.png" width="700" alt="Live camera image and object detection results in the Gimbal Dashboard">
</p>

Confirm that the current model is `YOLO11n Detection`, that the live camera image and object detection boxes are visible, and that the WebSocket status is `Connected`.

The reCamera example application is now ready, and you can proceed to start the ROS 2 application.

> Note: The interface may vary slightly between reCamera OS versions.

Related resources:

- [reCamera Gimbal Getting Started](https://wiki.seeedstudio.com/recamera_gimbal_getting_started/)  
  Covers initial device setup, network configuration, and basic Gimbal operation.
- [Develop with Node-RED on reCamera](https://wiki.seeedstudio.com/recamera_develop_with_node-red/)  
  Introduces the reCamera workspace, Node-RED flows, and node development.
- [SenseCraft AI Applications](https://sensecraft.seeed.cc/ai/application/)  
  Provides the reCamera Gimbal example flow used by this project.

## 2. Install ROS 2 Humble

This project was developed and tested with Ubuntu 22.04 and ROS 2 Humble.

> The following steps have been verified with Ubuntu 22.04 and ROS 2 Humble. The ROS 2 repository setup method may change as the official instructions are updated. If you encounter problems during installation, refer to the [official ROS 2 Humble installation guide](https://docs.ros.org/en/humble/Installation/Ubuntu-Install-Debs.html).

If ROS 2 Humble, `colcon`, and `rosdep` are already available, skip this section and continue directly to section 3 to install and build the project.

### 2.1 Update the System and Install Basic Tools

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y software-properties-common curl git
sudo add-apt-repository universe
```

### 2.2 Add the ROS 2 Repository

```bash
sudo curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key \
    -o /usr/share/keyrings/ros-archive-keyring.gpg
```

```bash
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] \
http://packages.ros.org/ros2/ubuntu $(. /etc/os-release && echo $UBUNTU_CODENAME) main" \
| sudo tee /etc/apt/sources.list.d/ros2.list > /dev/null
```

### 2.3 Install ROS 2 Humble Desktop

```bash
sudo apt update
sudo apt install -y ros-humble-desktop
```

### 2.4 Install Build Tools

```bash
sudo apt install -y python3-colcon-common-extensions python3-rosdep
sudo rosdep init
```

`colcon` builds the ROS 2 workspace, while `rosdep` installs project dependencies. Run `sudo rosdep init` only when configuring `rosdep` for the first time. Skip it if `rosdep` has already been initialized on the system.

### 2.5 Configure the ROS 2 Environment

```bash
echo 'source /opt/ros/humble/setup.bash' >> ~/.bashrc
```

```bash
source /opt/ros/humble/setup.bash
```

The first command configures new terminals to load the ROS 2 environment automatically and only needs to be run once. The second command loads the ROS 2 environment in the current terminal immediately.

### 2.6 Verify the Installation

```bash
ros2 --help
```

If the ROS 2 command help is displayed normally, the ROS 2 environment has been installed successfully.

## 3. Install and Build the Project

### 3.1 Create a Workspace and Clone the Project

```bash
source /opt/ros/humble/setup.bash
```

```bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src
```

```bash
git clone https://github.com/47982/recamera_ros2_vision.git
```

### 3.2 Install Project Dependencies

```bash
cd ~/ros2_ws
```

```bash
rosdep update
rosdep install --from-paths src --ignore-src -r -y
```

### 3.3 Build and Source the Workspace

```bash
colcon build \
  --symlink-install \
  --packages-select recamera_vision
```

```bash
source install/setup.bash
```

After opening a new terminal, source the ROS 2 environment and the project workspace again:

```bash
source /opt/ros/humble/setup.bash
source ~/ros2_ws/install/setup.bash
```

## 4. Run the Demo

Before running the demo, make sure that the current terminal has sourced the ROS 2 environment and the project workspace:

```bash
source /opt/ros/humble/setup.bash
source ~/ros2_ws/install/setup.bash
```

### 4.1 Start the reCamera ROS 2 Node

Replace `<RECAMERA_IP>` with the reCamera local network IP obtained earlier:

```bash
ros2 launch recamera_vision recamera_vision.launch.py \
  recamera_ip:=<RECAMERA_IP>
```

For example, if the device local network IP is `192.168.14.54`:

```bash
ros2 launch recamera_vision recamera_vision.launch.py \
  recamera_ip:=192.168.14.54
```

Enter only the IP address for `recamera_ip`. Do not include `http://`, `ws://`, or `:8090`.

After the connection succeeds, logs similar to the following are displayed:

```text
reCamera Vision Node started
reCamera WebSocket URL: ws://192.168.14.54:8090
Connected to reCamera WebSocket: ws://192.168.14.54:8090
```

### 4.2 Start the Detection Viewer

Keep the reCamera ROS 2 node running in the previous terminal.

Open a new terminal and source the ROS 2 environment and the project workspace:

```bash
source /opt/ros/humble/setup.bash
source ~/ros2_ws/install/setup.bash
```

```bash
ros2 run recamera_vision recamera_detection_viewer
```

The Viewer opens an OpenCV window named `reCamera Detection Viewer` and displays:

- The reCamera camera image
- Object detection boxes
- Class names
- Confidence scores

The Viewer only subscribes to ROS 2 topics. It does not connect to reCamera again or publish another image topic.

### 4.3 Optional: Monitor Detection Results in the Terminal

If a graphical interface is not needed, or if you want to confirm that detection data is being received first, run:

```bash
ros2 run recamera_vision recamera_detection_monitor
```

Example output:

```text
Detected: person
Confidence: 0.87
BBox: center=(320, 240), size=(120, 260)
```

## ROS 2 Topics

| Topic | Message type | Description |
|---|---|---|
| `/recamera/detections` | `vision_msgs/msg/Detection2DArray` | Object classes, confidence scores, and pixel-coordinate bounding boxes |
| `/recamera/image/compressed` | `sensor_msgs/msg/CompressedImage` | JPEG images output by reCamera |

The core node publishes image data received in reCamera WebSocket messages to the compressed image topic. Detection messages and their corresponding images use the same ROS timestamp, allowing the Viewer to match them.

Common inspection commands:

List the current topics:

```bash
ros2 topic list -t
```

Display one detection message:

```bash
ros2 topic echo /recamera/detections --once
```

Check the detection result publication rate:

```bash
ros2 topic hz /recamera/detections
```

Check the compressed image publication rate:

```bash
ros2 topic hz /recamera/image/compressed
```

## Troubleshooting

### Unable to Connect to reCamera

Check the following:

- Whether `recamera_ip` is correct.
- Whether the ROS 2 host and reCamera can reach each other over the network.
- Whether the example flow is running normally on reCamera.

If the WebSocket connection is interrupted, the current node does not reconnect automatically. Restart the ROS 2 node.

### Viewer Does Not Display an Image

Check whether the image topic is publishing data:

```bash
ros2 topic hz /recamera/image/compressed
```

If the image topic has no data, first confirm that the Gimbal Dashboard flow and camera preview are running normally on reCamera.

## Limitations

- This project has currently been tested only with reCamera Gimbal, Ubuntu 22.04, and ROS 2 Humble.
- Only YOLO object detection result conversion is supported. Segmentation, pose estimation, and classification results are not handled.
- The WebSocket port is currently fixed to `8090`, and the node does not reconnect automatically after the connection is interrupted.
- The OpenCV Viewer requires a graphical desktop environment and depends on image data provided by reCamera.

## Project Structure

The Git repository directory is named `recamera_ros2_vision`, while the ROS 2 package is named `recamera_vision`.

```text
recamera_ros2_vision/
├── docs/                                   # Screenshots used by the README files
├── launch/
│   └── recamera_vision.launch.py          # ROS 2 launch file
├── recamera_vision/
│   ├── __init__.py
│   ├── recamera_vision_node.py            # WebSocket → ROS 2 core node
│   ├── recamera_detection_viewer.py       # OpenCV visualization
│   └── recamera_detection_monitor.py      # Terminal detection result display
├── resource/
│   └── recamera_vision
├── test/
│   ├── test_copyright.py
│   ├── test_flake8.py
│   └── test_pep257.py
├── .gitignore
├── LICENSE
├── package.xml
├── README.md
├── README-CN.md
├── setup.cfg
└── setup.py
```

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).
