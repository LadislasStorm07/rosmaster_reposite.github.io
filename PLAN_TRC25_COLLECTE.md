# 🤖 PLAN D'EXÉCUTION - ROSMaster COLLECTE TRC 2025

**Auteur:** GitHub Copilot  
**Date:** 12 Janvier 2026  
**Status:** Plan Complet v1.0  
**Environnement:** Simulation Gazebo (Phase 1), Hardware réel (Phase 2+)

---

## 📋 TABLE DES MATIÈRES

1. [Vue d'ensemble du système](#vue-densemble)
2. [Architecture générale](#architecture)
3. [Spécifications du hardware](#hardware)
4. [Phase 1: Configuration & Simulation](#phase-1)
5. [Phase 2: Contrôle des servo-moteurs](#phase-2)
6. [Phase 3: Détection & Localisation](#phase-3)
7. [Phase 4: Navigation Autonome](#phase-4)
8. [Phase 5: Collecte](#phase-5)
9. [Phase 6: Intégration Complète](#phase-6)
10. [Timeline & Jalons](#timeline)
11. [Tests & Validation](#tests)

---

## <a name="vue-densemble"></a>📊 VUE D'ENSEMBLE DU SYSTÈME

### Mission du ROSMaster (5 minutes)

```
START (Centre Arène)
    ↓
[PHASE 1] Scan QR Codes (10 quartiers)
    ↓ Learn: locations, types, quantities
[PHASE 2] Plan Route Optimale
    ↓ TSP/A* algorithm
[PHASE 3] Navigate Autonome
    ↓ SLAM + Path Planning
[PHASE 4] Collecter Cubes
    ↓ Open Paillettes → Close → Capture
[PHASE 5] Déposer Zone Dépôt
    ↓ Équipe transfère sur convoyeur
[PHASE 6] Bras Trie (en parallèle)
    ↓ IA classe chaque cube
[PHASE 7] Équipe Livre Corbeilles
    ↓ Vers usines (bleu/vert/rouge)
[BONUS] Robot Retour Centre
    ↓ +25 pts
END → Score Final
```

### Système de Scoring (5 min)

| Action | Points |
|--------|--------|
| Cube Ménagers collecté | 5 pts |
| Cube Recyclables collecté | 10 pts |
| Cube Dangereux collecté | 15 pts |
| Cube Ménagers trié correct | 5 pts |
| Cube Recyclables trié correct | 10 pts |
| Cube Dangereux trié correct | 15 pts |
| **Zone entière assainie** | **+30/60/90 pts** |
| Objet spécifique vers quartier infecté | +50 pts |
| Robot au centre avant fin | +25 pts |
| Temps restant (par 10s) | +20 pts |

**Pénalités principales:**
- Mauvais tri: -10 pts
- Dépôt incorrect corbeille: -20 pts
- Sortie zone: -5 pts
- Zone adverse: -75 pts / 5 sec
- Intervention non-autorisée: -15 pts

---

## <a name="architecture"></a>🏗️ ARCHITECTURE GÉNÉRALE

### 1. Composants Physiques

```
┌─────────────────────────────────────────────┐
│          ROSMASTER X3                       │
│  ┌──────────────────────────────────────┐   │
│  │ Jetson Nano                          │   │
│  ├──────────────────────────────────────┤   │
│  │ • ROS2 Humble Runtime                │   │
│  │ • SLAM (slam_toolbox)                │   │
│  │ • Navigation (nav2)                  │   │
│  │ • IA Inference (TensorFlow/PyTorch)  │   │
│  └──────────────────────────────────────┘   │
│                                             │
│  Capteurs:                                  │
│  • RPlidar A2 (LIDAR) → /scan               │
│  • Orbbec Astra (RGB-D) → /camera/image_raw│
│                                             │
│  Actionneurs:                               │
│  • 2x Roues (moteurs DC)                    │
│  • 2x Servo MG995 (Paillettes)              │
│  • Bac fixe (devant robot)                  │
│                                             │
│  Comms:                                     │
│  • WiFi ROS2 bridge (à l'arène)             │
│  • Topics ROS2 standard                     │
└─────────────────────────────────────────────┘

        ↓ Wireless ROS2 Network ↓

┌─────────────────────────────────────────────┐
│     STATION DE TRI (Équipe)                 │
│  ┌──────────────────────────────────────┐   │
│  │ Dofbot Jetson Nano + Caméra          │   │
│  │ • Bras Robotique 6-DOF               │   │
│  │ • Vision CNN (tri automatique)       │   │
│  │ • 3 Corbeilles: Bleu/Vert/Rouge      │   │
│  └──────────────────────────────────────┘   │
│                                             │
│  Convoyeur (fabriqué par équipe)            │
│  Reçoit cubes du ROSMaster                  │
│  → Bras trie → Corbeilles                   │
│                                             │
│  Usines Distribution (3 zones):             │
│  • Usine Compostage (Déchets Ménagers)      │
│  • Usine Incinération (Déchets Dangereux)   │
│  • Usine Recyclage (Déchets Recyclables)    │
└─────────────────────────────────────────────┘
```

### 2. Architecture ROS2

```
Packages à créer dans ~/trc_ws/src/:

├── servo_control/
│   ├── servo_controller_node.py (contrôle paillettes)
│   ├── CMakeLists.txt
│   └── package.xml
│
├── qr_scanner/
│   ├── qr_reader_node.py (scan codes QR)
│   ├── CMakeLists.txt
│   └── package.xml
│
├── cube_detection/
│   ├── cube_detector_node.py (détecte cubes)
│   ├── models/ (CNN model)
│   ├── CMakeLists.txt
│   └── package.xml
│
├── slam_nav/
│   ├── slam_launcher.launch.py
│   ├── nav_config/
│   ├── CMakeLists.txt
│   └── package.xml
│
├── path_planner/
│   ├── path_planner_node.py (TSP/A*)
│   ├── CMakeLists.txt
│   └── package.xml
│
├── collection_manager/
│   ├── collection_node.py (automata collecte)
│   ├── CMakeLists.txt
│   └── package.xml
│
└── mission_manager/
    ├── mission_controller.py (orchestration)
    ├── CMakeLists.txt
    └── package.xml
```

### 3. Topics ROS2 Principaux

```
/cmd_vel (Twist) ← Nav2 steering
/odom (Odometry) ← Robot pose
/scan (LaserScan) ← LIDAR data
/camera/image_raw (Image) ← Orbbec RGB

/servo/left_command (Int32: 0-180°)
/servo/right_command (Int32: 0-180°)
/gripper_command (String: "OPEN"/"CLOSE")

/detected_cubes (DetectionArray)
/qr_data (QRCodeData)
/current_target (PoseStamped)
/mission_state (String: "SCANNING"/"PLANNING"/etc)
/score (Int32)
```

---

## <a name="hardware"></a>⚙️ SPÉCIFICATIONS DU HARDWARE

### Servo-Moteurs MG995

| Paramètre | Valeur |
|-----------|--------|
| Modèle | MG995 (Standard Digital Servo) |
| Voltage | 4.8-7.2V |
| Vitesse (4.8V) | 0.19 sec/60° |
| Torque (4.8V) | 13 kg-cm |
| Angle de rotation | 0-180° |
| **À CONFIRMER** | Angles pour OPEN/CLOSE |
| **À CONFIRMER** | Force suffisante pour cube? |

**Connexion GPIO:**
- Servo Gauche (Paillette gauche): GPIO pin X (à confirmer)
- Servo Droit (Paillette droite): GPIO pin Y (à confirmer)
- Alimentation: Batterie 5V dedicated

### Bac de Collecte

| Aspect | Détail |
|--------|--------|
| Configuration | Bac FIXE devant robot |
| Paillettes | 2x servo-moteurs mobiles |
| Mécanisme | Ouverture/Fermeture pour capturer |
| Capacité | À déterminer via tests |
| Forme cubes | 10cm × 10cm × 10cm (standard) |

### Caméra Orbbec Astra

| Paramètre | Valeur |
|-----------|--------|
| Type | RGB-D (Colour + Depth) |
| Résolution RGB | 1280×960 @ 30Hz |
| Résolution Depth | 640×480 @ 30Hz |
| Distance min | 0.3m |
| Distance max | 5.0m |
| FOV | 60° (H) × 49° (V) |
| Interface | USB 3.0 |
| ROS Driver | ros2_astra_camera |

---

## <a name="cao-integration"></a>📐 INTÉGRATION DU MODEL 3D

### Structure des fichiers

Ton model `collection_mechanism.step` doit être intégré ainsi:

```
~/trc_ws/src/collection_gripper/
├── urdf/
│   ├── collection_gripper.urdf
│   └── collection_gripper.urdf.xacro
├── meshes/
│   ├── bac_collecte.stl
│   ├── paillette_left.stl
│   ├── paillette_right.stl
│   └── collection_mechanism.step (source)
├── launch/
│   ├── display.launch.py
│   └── gazebo.launch.py
└── config/
    └── gripper_control.yaml
```

### Conversion STEP → STL → URDF

**Étape 1: Export STL depuis FreeCAD**
```bash
# Ouvrir FreeCAD
# File → Open → collection_mechanism.step
# Pour chaque part:
#   - Sélectionner Part dans l'arborescence
#   - File → Export As → format STL
#   - Sauvegarder dans ~/trc_ws/src/collection_gripper/meshes/
# Fichiers attendus:
#   - bac_collecte.stl (le bac principal)
#   - paillette_left.stl (bras gauche)
#   - paillette_right.stl (bras droit)
```

**Étape 2: Générer URDF automatiquement**
```bash
cd ~/trc_ws
python3 convert_step_to_urdf.py collection_mechanism.step
# Génère: collection_gripper/urdf/collection_gripper.urdf
```

**Étape 3: Valider l'intégration**
```bash
# Vérifier les meshes dans le URDF
grep -n "mesh" ~/trc_ws/src/collection_gripper/urdf/collection_gripper.urdf

# Les chemins doivent pointer vers les fichiers STL locaux
# package://collection_gripper/meshes/bac_collecte.stl ✓
# package://collection_gripper/meshes/paillette_left.stl ✓
# package://collection_gripper/meshes/paillette_right.stl ✓
```

### Utilité du Model CAO

```python
# Dans ton code ROS2, accès aux dimensions exactes:

from urdf_parser_py.urdf import URDF

robot_urdf = URDF.from_xml_file('collection_gripper.urdf')

# Propriétés géométriques:
gripper_base = robot_urdf.link_map['gripper_base']
bac_volume = gripper_base.visual.geometry.mesh  # Récupère les dimensions

# Joints servos:
left_servo = robot_urdf.joint_map['paillette_left_joint']
right_servo = robot_urdf.joint_map['paillette_right_joint']

# Angles limites (doivent être 0 et 180°):
print(f"Left servo angle min: {left_servo.limit.lower}")
print(f"Left servo angle max: {left_servo.limit.upper}")
```

### Documentation complète
📌 Voir [COLLECTION_SYSTEM_SPECS.md](COLLECTION_SYSTEM_SPECS.md) pour plus de détails

---

## <a name="phase-1"></a>🔧 PHASE 1: Configuration & Simulation

### Objectif
Configurer l'environnement ROS2 et valider le simulateur Gazebo.

### Étapes

#### 1.1 Compiler l'environnement ROS2

```bash
cd ~/Desktop/rosmaster_trainning/2025-ROS-Ressources
source configure.sh

# Ce script:
# - Crée ~/trc_ws/src/
# - Clone les packages ROS
# - Compile avec colcon
# - Crée ~/trc_ws/install/setup.bash
```

**Validation:**
```bash
source ~/trc_ws/install/setup.bash
ros2 pkg list | grep x3_control
ros2 pkg list | grep x3_description
```

#### 1.2 Lancer le simulateur Gazebo

```bash
# Terminal 1: Lancer Gazebo
ros2 launch sim_trc sim_trc_no_gpu.launch.py

# Terminal 2: Tester joystick (téléop)
ros2 run x3_control yahboom_joy_X3.py

# Terminal 3: Monitor topics
ros2 topic list
ros2 topic echo /cmd_vel
```

**Points de contrôle:**
- ✅ Gazebo window s'ouvre
- ✅ Arène TRC2025 visible (5m × 5m)
- ✅ ROSMaster X3 spawned au centre
- ✅ Joystick contrôle robot (mouvement)
- ✅ Aucun erreur ROS dans les terminaux

#### 1.3 Mapper l'Arène

**Tâche:** Localiser les 10 quartiers en Gazebo

```
Zone 1 (Résidentielle) - Coin haut-gauche:
  ├─ Haie-Vive (QR code 1)
  ├─ Tampouy (QR code 2)
  └─ Erevan (QR code 3)

Zone 2 (Commerciale) - Coin bas-gauche:
  ├─ Missebo (QR code 4)
  ├─ Nabi Yaar (QR code 5)
  ├─ BeauSéjour (QR code 6)
  └─ GDIZ (QR code 7)

Zone 3 (Industrielle) - Coin droit:
  ├─ Arkadia (QR code 8)
  ├─ Toamasina (QR code 9)
  └─ Morocco Mall (QR code 10)

Zone de Dépôt: Au centre (fixe)
Usines Distribution: À périphérie (3 zones)
```

**Résultat:** Fichier `arena_map.yaml` avec positions [x, y, angle]

---

## <a name="phase-2"></a>🎮 PHASE 2: Contrôle des Servo-Moteurs

### Objectif
Implémenter et tester le contrôle des paillettes MG995.

### 2.1 Configuration PWM

**MG995 nécessite:**
- PWM frequency: 50 Hz (période 20ms)
- Pulse width: 1.0ms = 0°, 1.5ms = 90°, 2.0ms = 180°

**À CONFIRMER avec ton setup:**
- Angles exacts pour: OPEN position, CLOSE position
- Force suffisante pour retenir cube?

### 2.2 Créer Package ROS2 `servo_control`

```bash
cd ~/trc_ws/src
ros2 pkg create --build-type ament_python servo_control
```

**Structure:**
```
servo_control/
├── servo_control/
│   ├── __init__.py
│   ├── servo_controller_node.py
│   └── servo_driver.py
├── package.xml
├── setup.py
└── launch/
    └── servo_controller.launch.py
```

### 2.3 Code: servo_driver.py

```python
#!/usr/bin/env python3
"""
MG995 Servo Driver
Controls two servo motors for gripper paillettes
"""

import RPi.GPIO as GPIO  # Or Jetson GPIO
import time

class MG995ServoDriver:
    def __init__(self, left_pin=23, right_pin=24, frequency=50):
        """
        Args:
            left_pin: GPIO pin for left servo
            right_pin: GPIO pin for right servo
            frequency: PWM frequency (50Hz for MG995)
        """
        self.left_pin = left_pin
        self.right_pin = right_pin
        self.frequency = frequency
        self.min_pulse = 1.0  # 0°
        self.max_pulse = 2.0  # 180°
        self.center_pulse = 1.5  # 90°
        
        # Setup GPIO
        GPIO.setmode(GPIO.BCM)
        GPIO.setup(self.left_pin, GPIO.OUT)
        GPIO.setup(self.right_pin, GPIO.OUT)
        
        # Create PWM instances
        self.pwm_left = GPIO.PWM(self.left_pin, self.frequency)
        self.pwm_right = GPIO.PWM(self.right_pin, self.frequency)
        
        # Start PWM
        self.pwm_left.start(0)
        self.pwm_right.start(0)
    
    def angle_to_duty_cycle(self, angle):
        """Convert angle (0-180) to PWM duty cycle (0-100)"""
        pulse_ms = self.min_pulse + (angle / 180.0) * (self.max_pulse - self.min_pulse)
        duty_cycle = (pulse_ms / 20.0) * 100  # 20ms = full period at 50Hz
        return duty_cycle
    
    def set_angle(self, left_angle, right_angle):
        """Set servo angles in degrees"""
        left_duty = self.angle_to_duty_cycle(left_angle)
        right_duty = self.angle_to_duty_cycle(right_angle)
        
        self.pwm_left.ChangeDutyCycle(left_duty)
        self.pwm_right.ChangeDutyCycle(right_duty)
    
    def open_gripper(self):
        """Open paillettes - ANGLES À CONFIRMER"""
        self.set_angle(0, 0)
        print("Gripper OPEN")
    
    def close_gripper(self):
        """Close paillettes - ANGLES À CONFIRMER"""
        self.set_angle(180, 180)
        print("Gripper CLOSE")
    
    def cleanup(self):
        """Stop PWM and cleanup GPIO"""
        self.pwm_left.stop()
        self.pwm_right.stop()
        GPIO.cleanup()
```

### 2.4 Code: servo_controller_node.py

```python
#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Int32
from servo_control.servo_driver import MG995ServoDriver

class ServoControllerNode(Node):
    def __init__(self):
        super().__init__('servo_controller')
        
        # Initialize driver
        self.servo_driver = MG995ServoDriver(left_pin=23, right_pin=24)
        
        # Subscribers
        self.gripper_sub = self.create_subscription(
            String, 
            '/gripper_command',
            self.gripper_callback,
            10
        )
        
        self.left_angle_sub = self.create_subscription(
            Int32,
            '/servo/left_angle',
            self.left_angle_callback,
            10
        )
        
        self.right_angle_sub = self.create_subscription(
            Int32,
            '/servo/right_angle',
            self.right_angle_callback,
            10
        )
        
        self.get_logger().info("Servo Controller Node started")
    
    def gripper_callback(self, msg):
        if msg.data == "OPEN":
            self.servo_driver.open_gripper()
        elif msg.data == "CLOSE":
            self.servo_driver.close_gripper()
    
    def left_angle_callback(self, msg):
        # Direct angle control
        pass
    
    def right_angle_callback(self, msg):
        # Direct angle control
        pass
    
    def destroy_node(self):
        self.servo_driver.cleanup()
        super().destroy_node()

def main(args=None):
    rclpy.init(args=args)
    node = ServoControllerNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

### 2.5 Tests

```bash
# Terminal 1: Launch node
ros2 run servo_control servo_controller_node

# Terminal 2: Test commands
ros2 topic pub /gripper_command std_msgs/String "data: 'OPEN'"
sleep 1
ros2 topic pub /gripper_command std_msgs/String "data: 'CLOSE'"
```

**Validation en simulation:**
- ✅ Topics `/gripper_command` reçus
- ✅ Paillettes réagissent en Gazebo
- ✅ Timing OK (pas de lag)

---

## <a name="phase-3"></a>👁️ PHASE 3: Détection & Localisation

### 3.1 QR Code Scanning

#### Package ROS2 `qr_scanner`

```python
# qr_reader_node.py
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import String
from cv_bridge import CvBridge
import cv2
import pyzbar.pyzbar as pyzbar
import json

class QRScannerNode(Node):
    def __init__(self):
        super().__init__('qr_scanner')
        
        # Subscribers
        self.image_sub = self.create_subscription(
            Image,
            '/camera/image_raw',
            self.image_callback,
            10
        )
        
        # Publishers
        self.qr_data_pub = self.create_publisher(String, '/qr_data', 10)
        
        self.bridge = CvBridge()
        self.scanned_codes = {}
    
    def image_callback(self, msg):
        cv_image = self.bridge.imgmsg_to_cv2(msg, "bgr8")
        
        # Detect QR codes
        barcodes = pyzbar.decode(cv_image)
        
        for barcode in barcodes:
            barcodes_data = barcode.data.decode("utf-8")
            
            # Parse JSON from QR code
            try:
                qr_info = json.loads(barcodes_data)
                
                # Store quartier info
                quartier_name = qr_info.get('name')
                self.scanned_codes[quartier_name] = qr_info
                
                self.get_logger().info(f"Scanned QR: {quartier_name}")
                
                # Publish
                msg_out = String()
                msg_out.data = json.dumps(qr_info)
                self.qr_data_pub.publish(msg_out)
            except:
                pass

def main(args=None):
    rclpy.init(args=args)
    node = QRScannerNode()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

**QR Code Format (JSON):**
```json
{
  "quartier_id": 1,
  "name": "Haie-Vive",
  "zone": "residential",
  "position": {"x": 1.5, "y": 2.0},
  "cube_count": 5,
  "waste_types": ["menagers"],
  "points": 5
}
```

### 3.2 Détection des Cubes

#### Package ROS2 `cube_detection`

Simple CNN 2-class: "cube" vs "no_cube"

```python
# cube_detector_node.py
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import String
from cv_bridge import CvBridge
import cv2
import torch
import torchvision.transforms as transforms
from PIL import Image as PILImage
import numpy as np

class CubeDetectorNode(Node):
    def __init__(self):
        super().__init__('cube_detector')
        
        # Load model (À ENTRAÎNER)
        self.model = torch.load('/path/to/cube_model.pth')
        self.model.eval()
        
        self.image_sub = self.create_subscription(
            Image,
            '/camera/image_raw',
            self.image_callback,
            10
        )
        
        self.detection_pub = self.create_publisher(String, '/detected_cubes', 10)
        self.bridge = CvBridge()
    
    def image_callback(self, msg):
        cv_image = self.bridge.imgmsg_to_cv2(msg, "bgr8")
        
        # Detect cubes using CNN
        # Simple sliding window approach
        h, w = cv_image.shape[:2]
        cubes = []
        
        for y in range(0, h-64, 16):
            for x in range(0, w-64, 16):
                patch = cv_image[y:y+64, x:x+64]
                
                # Inference
                with torch.no_grad():
                    tensor = transforms.ToTensor()(PILImage.fromarray(patch))
                    output = self.model(tensor.unsqueeze(0))
                    prob_cube = torch.softmax(output, dim=1)[0, 1].item()
                
                if prob_cube > 0.7:
                    cubes.append({'x': x, 'y': y, 'confidence': prob_cube})
        
        # Publish
        msg_out = String()
        msg_out.data = str(cubes)
        self.detection_pub.publish(msg_out)

def main(args=None):
    rclpy.init(args=args)
    node = CubeDetectorNode()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

### 3.3 SLAM & Navigation

#### Package ROS2 `slam_nav`

Utilise `slam_toolbox` + `nav2`:

```bash
# Installation
sudo apt install ros-humble-slam-toolbox
sudo apt install ros-humble-navigation2
sudo apt install ros-humble-nav2-bringup
```

```yaml
# slam_nav/launch/slam.launch.py
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='slam_toolbox',
            executable='sync_slam_toolbox_node',
            name='slam_toolbox',
            parameters=['/path/to/slam_config.yaml']
        ),
    ])
```

---

## <a name="phase-4"></a>🗺️ PHASE 4: Navigation Autonome

### 4.1 Path Planning (TSP)

#### Package ROS2 `path_planner`

```python
# path_planner_node.py
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from std_msgs.msg import String
import json
import math
from itertools import permutations

class PathPlannerNode(Node):
    def __init__(self):
        super().__init__('path_planner')
        
        self.qr_sub = self.create_subscription(String, '/qr_data', self.qr_callback, 10)
        self.target_pub = self.create_publisher(PoseStamped, '/current_target', 10)
        
        self.quartiers = {}
        self.current_position = [0, 0]  # Start at center
        self.collected = set()
    
    def qr_callback(self, msg):
        qr_info = json.loads(msg.data)
        quartier_name = qr_info['name']
        position = qr_info['position']
        self.quartiers[quartier_name] = position
    
    def distance(self, p1, p2):
        return math.sqrt((p1[0]-p2[0])**2 + (p1[1]-p2[1])**2)
    
    def solve_tsp_greedy(self):
        """Travelling Salesman Problem - Greedy nearest neighbor"""
        remaining = set(self.quartiers.keys()) - self.collected
        path = []
        current = self.current_position
        
        while remaining:
            nearest = min(remaining, 
                         key=lambda q: self.distance(current, 
                                                    [self.quartiers[q]['x'], 
                                                     self.quartiers[q]['y']]))
            path.append(nearest)
            current = [self.quartiers[nearest]['x'], self.quartiers[nearest]['y']]
            remaining.remove(nearest)
        
        return path
    
    def get_next_target(self):
        path = self.solve_tsp_greedy()
        if path:
            return path[0]
        return None

def main(args=None):
    rclpy.init(args=args)
    node = PathPlannerNode()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

---

## <a name="phase-5"></a>🎪 PHASE 5: Système de Collecte

### 5.1 Collection Manager

#### Package ROS2 `collection_manager`

```python
# collection_node.py
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from std_msgs.msg import String, Int32
import time

class CollectionManagerNode(Node):
    def __init__(self):
        super().__init__('collection_manager')
        
        # Publishers
        self.cmd_vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.gripper_pub = self.create_publisher(String, '/gripper_command', 10)
        
        # Subscribers
        self.detected_cubes_sub = self.create_subscription(
            String, '/detected_cubes', self.cube_detection_callback, 10
        )
        self.target_sub = self.create_subscription(
            String, '/current_target', self.target_callback, 10
        )
        
        self.state = "IDLE"
        self.current_target = None
    
    def target_callback(self, msg):
        self.current_target = msg.data
        self.state = "NAVIGATING_TO_TARGET"
    
    def cube_detection_callback(self, msg):
        # Si cube détecté près du robot
        self.state = "COLLECTING"
        self.collect_cube()
    
    def collect_cube(self):
        """Sequence de collecte"""
        # 1. Open gripper
        msg = String()
        msg.data = "OPEN"
        self.gripper_pub.publish(msg)
        time.sleep(0.5)
        
        # 2. Move forward slowly
        vel = Twist()
        vel.linear.x = 0.1  # 10 cm/s
        self.cmd_vel_pub.publish(vel)
        time.sleep(1.0)  # Avancer 10cm
        
        # 3. Close gripper
        msg.data = "CLOSE"
        self.gripper_pub.publish(msg)
        time.sleep(0.5)
        
        # 4. Stop
        vel.linear.x = 0.0
        self.cmd_vel_pub.publish(vel)
        
        self.state = "RETURNING_TO_DEPOT"
    
    def return_to_depot(self):
        """Navigate back to depot zone"""
        # Using nav2 goal
        pass

def main(args=None):
    rclpy.init(args=args)
    node = CollectionManagerNode()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

---

## <a name="phase-6"></a>🤝 PHASE 6: Intégration Complète

### 6.1 Mission Manager (Orchestration)

#### Package ROS2 `mission_manager`

```python
# mission_controller.py
import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Int32
from geometry_msgs.msg import Twist, PoseStamped
import time

class MissionControllerNode(Node):
    def __init__(self):
        super().__init__('mission_controller')
        
        # State machine
        self.state = "INITIALIZATION"
        self.match_duration = 5 * 60  # 5 minutes en secondes
        self.start_time = None
        self.score = 0
        
        # Publishers
        self.state_pub = self.create_publisher(String, '/mission_state', 10)
        self.score_pub = self.create_publisher(Int32, '/score', 10)
        self.cmd_vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.gripper_pub = self.create_publisher(String, '/gripper_command', 10)
        
        # Subscribers
        self.detected_cubes_sub = self.create_subscription(
            String, '/detected_cubes', self.cube_callback, 10
        )
        
        # Timer for main loop
        self.timer = self.create_timer(0.1, self.mission_loop)
        
        self.get_logger().info("Mission Controller initialized")
    
    def mission_loop(self):
        """Main mission orchestration loop"""
        
        if self.state == "INITIALIZATION":
            self.state = "SCANNING_QR"
            self.start_time = time.time()
            self.get_logger().info("STATE: SCANNING_QR")
        
        elif self.state == "SCANNING_QR":
            # Wait for QR data
            time.sleep(2)
            self.state = "PLANNING_ROUTE"
            self.get_logger().info("STATE: PLANNING_ROUTE")
        
        elif self.state == "PLANNING_ROUTE":
            # Wait for path planning
            time.sleep(1)
            self.state = "COLLECTING"
            self.get_logger().info("STATE: COLLECTING")
        
        elif self.state == "COLLECTING":
            # Main collection loop
            elapsed = time.time() - self.start_time
            if elapsed > self.match_duration:
                self.state = "BONUS_PHASE"
            # ... collection logic
        
        elif self.state == "BONUS_PHASE":
            # Try to return to center
            self.return_to_center()
            self.state = "FINISHED"
            self.get_logger().info("STATE: FINISHED")
        
        elif self.state == "FINISHED":
            self.timer.cancel()
            self.get_logger().info(f"Final Score: {self.score}")
        
        # Publish current state
        state_msg = String()
        state_msg.data = self.state
        self.state_pub.publish(state_msg)
        
        # Publish score
        score_msg = Int32()
        score_msg.data = self.score
        self.score_pub.publish(score_msg)
    
    def cube_callback(self, msg):
        # Update score when cube detected
        self.score += 5  # Default for menagers
    
    def return_to_center(self):
        """Navigate robot back to center"""
        # Set goal to center [2.5, 2.5]
        pass

def main(args=None):
    rclpy.init(args=args)
    node = MissionControllerNode()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

---

## <a name="timeline"></a>⏱️ TIMELINE & JALONS

### Semaine 1-2: Setup & Configuration

| Jour | Tâche | Livrables |
|------|-------|-----------|
| 1-2 | Phase 1.1: Compiler ROS2 | ✅ Workspace compilé |
| 3-4 | Phase 1.2: Lancer Gazebo | ✅ Simulateur fonctionnel |
| 5 | Phase 1.3: Mapper arène | ✅ `arena_map.yaml` |
| 6-7 | Phase 2: Servo control setup | ✅ Package `servo_control` |
| 8-9 | Phase 2.5: Tests servo | ✅ Paillettes fonctionnelles |
| 10-14 | Phase 3.1: QR scanning | ✅ Package `qr_scanner` |

### Semaine 3-4: Perception & Planification

| Jour | Tâche | Livrables |
|------|-------|-----------|
| 1-4 | Phase 3.2: Cube detection | ✅ Package `cube_detection` |
| 5-7 | Phase 3.3: SLAM setup | ✅ SLAM + Nav2 configuré |
| 8-10 | Phase 4: Path planning | ✅ Package `path_planner` |
| 11-14 | Phase 4 tests: Route optimization | ✅ TSP solver validé |

### Semaine 5-6: Collecte & Intégration

| Jour | Tâche | Livrables |
|------|-------|-----------|
| 1-5 | Phase 5: Collection system | ✅ Package `collection_manager` |
| 6-7 | Phase 5 tests: Capture cube | ✅ Capture fonctionnelle |
| 8-10 | Phase 6: Mission integration | ✅ Package `mission_manager` |
| 11-12 | Integration tests (Gazebo) | ✅ Full pipeline en simulation |
| 13-14 | Tuning & optimization | ✅ Performance optimisée |

---

## <a name="tests"></a>✅ TESTS & VALIDATION

### Tests Phase 1: Configuration

```bash
# Test 1.1: ROS2 compilation
colcon build --symlink-install
source ~/trc_ws/install/setup.bash
echo $ROS_PACKAGE_PATH

# Test 1.2: Gazebo
ros2 launch sim_trc sim_trc_no_gpu.launch.py
# Vérifier: Arena visible, robot spawné

# Test 1.3: Joystick
ros2 run x3_control yahboom_joy_X3.py
# Vérifier: Robot bouge avec joystick
```

### Tests Phase 2: Servo Control

```bash
# Test 2.1: PWM correct
ros2 run servo_control servo_controller_node

# Test 2.2: Open/Close
ros2 topic pub /gripper_command std_msgs/String "data: 'OPEN'"
sleep 1
ros2 topic pub /gripper_command std_msgs/String "data: 'CLOSE'"

# Vérifier: Paillettes se ferment/ouvrent en Gazebo
```

### Tests Phase 3: Perception

```bash
# Test 3.1: QR Scanning
ros2 run qr_scanner qr_reader_node
# Placer QR codes en face camera → check /qr_data topic

# Test 3.2: Cube Detection
ros2 run cube_detection cube_detector_node
# Placer cubes devant robot → check /detected_cubes topic

# Test 3.3: SLAM
ros2 launch slam_nav slam.launch.py
# LIDAR scan doit créer carte
```

### Tests Phase 4-6: Integration

```bash
# Test complet en simulation (5 min)
ros2 launch sim_trc sim_trc_no_gpu.launch.py &
ros2 run mission_manager mission_controller &

# Monitorer:
ros2 topic echo /mission_state    # État actuel
ros2 topic echo /score            # Score en temps réel
ros2 topic echo /cmd_vel          # Mouvement robot
```

### Critères d'Acceptation

| Critère | Validation |
|---------|-----------|
| Robot navigate arène autonomement | ✅ |
| Detect + scan QR codes | ✅ |
| Collect min 3 cubes | ✅ |
| Gripper open/close | ✅ |
| Return to depot | ✅ |
| Score affiché | ✅ |
| No ROS errors | ✅ |
| 5 min max duration | ✅ |

---

## 📝 NOTES IMPORTANTES

### À Confirmer

1. **Servo MG995:**
   - Angles exacts pour OPEN/CLOSE
   - Force suffisante pour cube?
   - GPIO pins utilisés?

2. **Bac de collecte:**
   - Capacité max cubes?
   - Dimensions bac?
   - Height offset (z) du bac?

3. **Arène Gazebo:**
   - Fichiers `.urdf` des cubes?
   - Fichiers `.world` de simulation?
   - Positions QR codes en Gazebo?

### Ressources Utiles

- **ROS2 Humble Docs:** https://docs.ros.org/en/humble/
- **Nav2:** https://navigation.ros.org/
- **SLAM Toolbox:** https://github.com/StanleyInnovation/slam_toolbox
- **OpenCV:** https://docs.opencv.org/
- **PyTorch:** https://pytorch.org/

### Équipe & Responsabilités

| Rôle | Responsabilité |
|------|-----------------|
| **Roboticien** | Hardware, servo config |
| **Programmeur ROS** | Packages ROS, orchestration |
| **ML Engineer** | IA cube detection, tri |
| **Opérateur** | Transfert convoyeur, livraisons |

---

## 🚀 COMMENCER

**Étape 1:**
```bash
cd ~/Desktop/rosmaster_trainning/2025-ROS-Ressources
source configure.sh
```

**Étape 2:**
```bash
ros2 launch sim_trc sim_trc_no_gpu.launch.py
```

**Étape 3:**
Répondre aux questions manquantes et commencer Phase 1 complète!

---

**Version:** 1.0  
**Dernière update:** 12 Janvier 2026  
**Status:** ✅ Ready to Execute
