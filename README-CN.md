# reCamera ROS 2 Vision Demo

[English](README.md)

本项目演示如何将 reCamera 上运行的 YOLO11n 目标检测结果接入 ROS 2，并提供终端监控和 OpenCV 可视化工具，方便快速验证检测结果。

## 项目简介

YOLO11n 推理运行在 reCamera 端。ROS 2 节点通过 WebSocket 接收 reCamera 输出的检测结果，并将目标类别、置信度和边界框转换为标准 `vision_msgs/msg/Detection2DArray` 消息，供其他 ROS 2 节点直接订阅和使用。

为方便演示和调试，项目同时将 reCamera 输出的 JPEG 图像发布为 `sensor_msgs/msg/CompressedImage`，并提供：

- **Detection Monitor**：在终端中显示类别、置信度和边界框等关键检测信息；
- **OpenCV Viewer**：同步显示相机画面、检测框、类别和置信度。

<p align="center">
  <img src="docs/ros2-demo-viewer-monitor.png" width="900" alt="Ubuntu 上运行的 OpenCV Viewer 和 Detection Monitor">
</p>

## 架构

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

reCamera 负责图像采集和 YOLO11n 推理，本项目主要负责将设备端检测结果转换为标准 ROS 2 消息，并提供辅助的终端监控和图像可视化功能。

## 准备工作

### ROS 2 主机

本项目在以下环境中开发和测试：

- Ubuntu 22.04
- ROS 2 Humble

同时需要：

- `colcon`：用于构建 ROS 2 工作空间
- `rosdep`：用于安装 ROS 2 包依赖
- 能够通过网络访问 reCamera
- 图形桌面环境（仅 OpenCV Viewer 需要）

### reCamera

本项目目前使用 **reCamera Gimbal** 完成开发和测试。

运行 Demo 前，需要确保：

- reCamera 已完成基础配置并接入网络；
- 设备端能够正常运行 `YOLO11n Detection` 示例；
- ROS 2 主机能够通过网络访问 reCamera。

> 本项目目前仅在 reCamera Gimbal 上完成实际验证。其他 reCamera 设备如果提供相同的 YOLO11n Detection 示例及 WebSocket 数据接口，理论上可以使用相同方式接入，但尚未进行实际测试。

## 1. 配置 reCamera

本项目使用运行在 reCamera Gimbal 上的 `YOLO11n Detection` 示例作为设备端检测程序。在运行 ROS 2 程序前，需要先完成 reCamera 的网络配置，并确认设备的工作区中已经存在 Gimbal Dashboard 示例流程。

### 1.1 连接设备并配置网络

使用 USB Type-C 将 reCamera 连接到电脑，然后在浏览器中访问：

```text
http://192.168.42.1
```

> 如果设备处于首次使用或恢复出厂设置后的默认状态，默认用户名和密码均为 `recamera`。

进入 Gimbal 预览仪表盘后，点击左侧的 `Network`，进入网络配置页面。

<p align="center">
  <img src="docs/recamera-dashboard-network-settings.png" width="700" alt="从 Gimbal 预览仪表盘打开网络配置">
</p>

在 Wi-Fi 列表中选择需要连接的无线网络，并输入对应密码完成连接。

<p align="center">
  <img src="docs/recamera-wifi-selection.png" width="700" alt="选择 reCamera 要连接的 Wi-Fi 网络">
</p>

连接成功后，点击当前已连接的 Wi-Fi 网络，查看设备获得的局域网 IP 地址。

<p align="center">
  <img src="docs/recamera-local-ip-address.png" width="700" alt="查看 reCamera 的局域网 IP 地址">
</p>

例如，上图中的设备 IP 地址为：

```text
192.168.14.54
```

后续部署示例程序以及启动 ROS 2 节点时，都需要使用这个 IP 地址。

### 1.2 使用局域网 IP 访问 reCamera

在浏览器中访问刚才获得的设备 IP 地址，例如：

```text
http://192.168.14.54
```

如果可以正常打开 reCamera 页面，说明电脑已经能够通过局域网访问设备。

<p align="center">
  <img src="docs/recamera-local-network-access.png" width="700" alt="通过局域网 IP 访问 reCamera">
</p>

接下来访问 reCamera 的 Node-RED 工作区：

```text
http://<RECAMERA_IP>/#/workspace
```

如果工作区中已经存在 Gimbal Dashboard 示例流程，界面与下图类似：

<p align="center">
  <img src="docs/recamera-workspace-gimbal-dashboard-flow.png" width="700" alt="工作区中是否存在示例程序">
</p>

检查工作区中是否已经存在 Gimbal Dashboard 示例流程：

- 如果已经存在 Gimbal Dashboard 示例流程，请跳过 1.3，直接进入 1.4 确认示例程序。
- 如果没有该示例流程，请继续执行 1.3，通过 SenseCraft AI 将示例程序部署到设备。

### 1.3 从 SenseCraft AI 部署示例程序

> 仅当设备的工作区中没有 Gimbal Dashboard 示例流程时，才需要执行本节。

打开 [SenseCraft AI 应用页面](https://sensecraft.seeed.cc/ai/application/)，登录后在应用商店中找到“reCamera 稳定器仪表板”示例。

<p align="center">
  <img src="docs/sensecraft-gimbal-dashboard-example.png" width="700" alt="在 SenseCraft AI 中找到 reCamera 稳定器仪表板示例">
</p>

进入示例程序页面，在网络部署方式中填写前面获取到的 reCamera IP 地址，例如：

```text
192.168.14.54
```

<p align="center">
  <img src="docs/sensecraft-network-deployment.png" width="700" alt="填写 reCamera IP 并选择网络部署">
</p>

点击“方式二：通过网络部署”。部署完成后，浏览器会进入 reCamera 的 Node-RED 工作区。

### 1.4 确认示例程序

在 Node-RED 工作区中，确认可以看到 Gimbal Dashboard 示例流程，并且 `camera` 和 `model` 节点显示为 `running`，界面应与下图类似：

<p align="center">
  <img src="docs/recamera-workspace-dashboard-button.png" width="700" alt="Node-RED 工作区中的 Gimbal Dashboard 示例流程">
</p>

点击右上角的 `Dashboard`，进入 Gimbal 预览页面。

<p align="center">
  <img src="docs/recamera-dashboard-detection-preview.png" width="700" alt="Gimbal Dashboard 中的实时画面和目标检测结果">
</p>

确认页面显示当前模型为 `YOLO11n Detection`，能够看到实时相机画面和目标检测框，并且 WebSocket 状态为 `Connected`。

至此，reCamera 端的示例程序已经准备完成，可以继续启动 ROS 2 端程序。

> 注意：不同 reCamera OS 版本的界面可能略有差异。

相关资料：

- [reCamera Gimbal 快速入门](https://wiki.seeedstudio.com/cn/recamera_gimbal_getting_started/)  
  用于设备首次使用、网络配置、Gimbal 基础操作等。
- [使用 Node-RED 开发 reCamera](https://wiki.seeedstudio.com/cn/recamera_develop_with_node-red/)  
  用于了解 reCamera 工作区、Node-RED 流程和节点开发。
- [SenseCraft AI Applications](https://sensecraft.seeed.cc/ai/application/)  
  用于查找并部署本项目使用的 reCamera Gimbal 示例流程。

## 2. 安装 ROS 2 Humble

本项目在 Ubuntu 22.04 + ROS 2 Humble 环境下开发和测试。

> 以下步骤已在 Ubuntu 22.04 + ROS 2 Humble 环境中实际验证。ROS 2 软件源配置方式可能随官方更新而变化；如安装过程中遇到问题，请参考 [ROS 2 Humble 官方安装文档](https://docs.ros.org/en/humble/Installation/Ubuntu-Install-Debs.html)。

如果已经安装 ROS 2 Humble，并且可以使用 `colcon` 和 `rosdep`，可以跳过本节，直接进入第 3 节安装和构建项目。

### 2.1 更新系统并安装基础工具

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y software-properties-common curl git
sudo add-apt-repository universe
```

### 2.2 添加 ROS 2 软件源

```bash
sudo curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key \
    -o /usr/share/keyrings/ros-archive-keyring.gpg
```

```bash
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] \
http://packages.ros.org/ros2/ubuntu $(. /etc/os-release && echo $UBUNTU_CODENAME) main" \
| sudo tee /etc/apt/sources.list.d/ros2.list > /dev/null
```

### 2.3 安装 ROS 2 Humble Desktop

```bash
sudo apt update
sudo apt install -y ros-humble-desktop
```

### 2.4 安装构建工具

```bash
sudo apt install -y python3-colcon-common-extensions python3-rosdep
sudo rosdep init
```

`colcon` 用于构建 ROS 2 工作空间，`rosdep` 用于安装项目依赖。`sudo rosdep init` 只需在首次配置 `rosdep` 时执行；如果系统已经初始化过 `rosdep`，可以跳过该命令。

### 2.5 配置 ROS 2 环境

```bash
echo 'source /opt/ros/humble/setup.bash' >> ~/.bashrc
```

```bash
source /opt/ros/humble/setup.bash
```

第一条命令让新终端自动加载 ROS 2 环境，只需执行一次；第二条命令让 ROS 2 环境在当前终端立即生效。

### 2.6 验证安装

```bash
ros2 --help
```

如果能够正常显示 ROS 2 命令帮助信息，说明 ROS 2 环境已经安装成功。

## 3. 安装和构建项目

### 3.1 创建工作空间并克隆项目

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

### 3.2 安装项目依赖

```bash
cd ~/ros2_ws
```

```bash
rosdep update
rosdep install --from-paths src --ignore-src -r -y
```

### 3.3 构建并加载工作空间

```bash
colcon build \
  --symlink-install \
  --packages-select recamera_vision
```

```bash
source install/setup.bash
```

打开新终端后，需要重新加载 ROS 2 和项目工作空间环境：

```bash
source /opt/ros/humble/setup.bash
source ~/ros2_ws/install/setup.bash
```

## 4. 运行 Demo

运行 Demo 前，请确保当前终端已经加载 ROS 2 和项目工作空间环境：

```bash
source /opt/ros/humble/setup.bash
source ~/ros2_ws/install/setup.bash
```

### 4.1 启动 reCamera ROS 2 节点

将 `<RECAMERA_IP>` 替换为前面获取到的 reCamera 局域网 IP：

```bash
ros2 launch recamera_vision recamera_vision.launch.py \
  recamera_ip:=<RECAMERA_IP>
```

例如，当设备的局域网 IP 为 `192.168.14.54` 时：

```bash
ros2 launch recamera_vision recamera_vision.launch.py \
  recamera_ip:=192.168.14.54
```

`recamera_ip` 只需要填写 IP 地址，不需要添加 `http://`、`ws://` 或 `:8090`。

连接成功后可以看到类似日志：

```text
reCamera Vision Node started
reCamera WebSocket URL: ws://192.168.14.54:8090
Connected to reCamera WebSocket: ws://192.168.14.54:8090
```

### 4.2 启动 Detection Viewer

保持上一个终端中的 reCamera ROS 2 节点继续运行。

打开一个新的终端，并加载 ROS 2 和项目工作空间环境：

```bash
source /opt/ros/humble/setup.bash
source ~/ros2_ws/install/setup.bash
```

```bash
ros2 run recamera_vision recamera_detection_viewer
```

Viewer 会打开一个名为 `reCamera Detection Viewer` 的 OpenCV 窗口，显示：

- reCamera 相机画面
- 目标检测框
- 类别名称
- 置信度

Viewer 只订阅 ROS 2 话题，不会再次连接 reCamera，也不会发布新的图像话题。

### 4.3 可选：在终端查看检测结果

如果不需要图形界面，或者希望先确认检测数据是否正常，可以运行：

```bash
ros2 run recamera_vision recamera_detection_monitor
```

输出示例：

```text
Detected: person
Confidence: 0.87
BBox: center=(320, 240), size=(120, 260)
```

## ROS 2 Topics

| Topic | Message type | 说明 |
|---|---|---|
| `/recamera/detections` | `vision_msgs/msg/Detection2DArray` | 目标类别、置信度和像素坐标边界框 |
| `/recamera/image/compressed` | `sensor_msgs/msg/CompressedImage` | reCamera 输出的 JPEG 图像 |

核心节点将 reCamera WebSocket 消息中的图像数据发布到压缩图像 Topic。检测消息和对应图像使用相同的 ROS 时间戳，Viewer 据此匹配两条消息。

常用检查命令：

查看当前 Topic：

```bash
ros2 topic list -t
```
查看一次检测结果：

```bash
ros2 topic echo /recamera/detections --once
```

查看检测结果发布频率：

```bash
ros2 topic hz /recamera/detections
```

查看压缩图像发布频率：

```bash
ros2 topic hz /recamera/image/compressed
```

## 常见问题

### 无法连接 reCamera

检查以下项目：

- `recamera_ip` 是否填写正确；
- ROS 2 主机与 reCamera 是否能够通过网络互相访问；
- reCamera 端示例流程是否已经正常运行。

如果 WebSocket 连接中断，当前节点不会自动重连，请重新启动 ROS 2 节点。

### Viewer 没有显示画面

检查图像话题是否有数据：

```bash
ros2 topic hz /recamera/image/compressed
```

如果图像 Topic 没有数据，请先确认 reCamera 端 Gimbal Dashboard 流程和相机预览是否正常运行。

## 限制

- 本项目目前仅在 reCamera Gimbal + Ubuntu 22.04 + ROS 2 Humble 环境下完成实际测试。
- 当前仅支持 YOLO 目标检测结果转换，不处理分割、姿态估计或分类结果。
- WebSocket 端口当前固定为 `8090`，连接断开后不会自动重连。
- OpenCV Viewer 需要图形桌面环境，并依赖 reCamera 提供图像数据。

## 项目结构

Git 仓库目录名为 `recamera_ros2_vision`，其中的 ROS 2 package 名为 `recamera_vision`。

```text
recamera_ros2_vision/
├── docs/                                   # README 使用的截图
├── launch/
│   └── recamera_vision.launch.py          # ROS 2 启动文件
├── recamera_vision/
│   ├── __init__.py
│   ├── recamera_vision_node.py            # WebSocket → ROS 2 核心节点
│   ├── recamera_detection_viewer.py       # OpenCV 可视化
│   └── recamera_detection_monitor.py      # 终端检测结果显示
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

本项目采用 MIT License，详见 [LICENSE](LICENSE)。
