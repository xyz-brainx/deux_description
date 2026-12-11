![deux_description](docs/readme/deux-video-homepage.gif)

# deux_description

이 저장소에는 XYZ DEUX의 URDF/xacro 모델, 메시, RViz 설정, launch 파일을 포함합니다.

## 빠른 시작

**필수 패키지:**
```bash
sudo apt install ros-jazzy-xacro ros-jazzy-robot-state-publisher \
  ros-jazzy-joint-state-publisher-gui ros-jazzy-rviz2
```

**빌드 및 실행:**
```bash
cd ~/DEUX/ros_ws
colcon build --packages-select deux_description
source install/setup.bash
ros2 launch deux_description deux.launch.py robot:=deux
```

## 패키지 구조

```
deux_description/
├── urdf/                          # URDF/Xacro 모델 정의
│   ├── deux/
│   │   └── deux.urdf.xacro        # [최상위] 몸통 + 양손 전체 조립
│   └── common/
│       ├── deux_body/
│       │   └── deux_body.urdf.xacro        # 몸통 (베이스, 리프트, 양팔, 4륜)
│       ├── left_hand/
│       │   └── deux_left_hand.urdf.xacro   # 왼손 (독립 실행 가능)
│       └── right_hand/
│           └── deux_right_hand.urdf.xacro  # 오른손 (독립 실행 가능)
│
├── meshes/                        # OBJ 메시 파일 (+MTL 재질), visual/collision 공용
│   └── common/
│       ├── deux_body/
│       ├── left_hand/
│       └── right_hand/
│
├── gazebo/                        # Gazebo 설정 (transmission, 마찰)
│   └── common/
│       ├── deux_body/deux_body.gazebo.xacro
│       ├── left_hand/deux_left_hand.gazebo.xacro
│       └── right_hand/deux_right_hand.gazebo.xacro
│
├── rviz/                          # RViz 설정 파일 (.rviz)
│   ├── deux.rviz
│   ├── deux_body.rviz
│   ├── left_hand.rviz
│   └── right_hand.rviz
│
├── launch/                        # Launch 파일
│   ├── deux.launch.py             # RViz 시각화 + 조인트 제어
│   └── gazebo.launch.py           # Gazebo 시뮬레이션
│
└── deux_description/
    └── __init__.py                # Python 패키지 모듈
```

메시 원본 단위는 cm이며 URDF에서 `scale="0.01 0.01 0.01"`로 참조합니다.

## 사용 방법

```bash
# 로봇 모델 선택 (기본값: deux)
ros2 launch deux_description deux.launch.py robot:=deux
# robot:= deux | deux_body | left_hand | right_hand

# Gazebo 시뮬레이션 (robot 인자는 동일)
ros2 launch deux_description gazebo.launch.py robot:=deux
```

**RViz에서:**
- 왼쪽 패널의 Joint State Publisher 슬라이더로 조인트 제어
- 로봇의 자세를 실시간으로 확인

| 모델 | 설명 | 이미지 |
|------|------|--------|
| `deux` | 전체 로봇 | <img src="docs/readme/deux.png" width="400" /> |
| `deux_body` | 몸통 | <img src="docs/readme/deux_body.png" width="400" /> |
| `left_hand` | 왼손 | <img src="docs/readme/left_hand.png" width="400" /> |
| `right_hand` | 오른손 | <img src="docs/readme/right_hand.png" width="400" /> |