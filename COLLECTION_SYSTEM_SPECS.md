# 🎪 Documentation Technique - Système de Collecte des Déchets

**ROSMaster X3 - Bac Collecte avec Paillettes MG995**

---

## 📋 TABLE DES MATIÈRES

1. [Vue d'ensemble mécanique](#overview)
2. [Spécifications techniques](#specs)
3. [Modèle 3D CAO](#cad)
4. [Conversion CAO → Simulation](#conversion)
5. [Intégration Gazebo](#gazebo)
6. [Tests & Validation](#tests)

---

## <a name="overview"></a>📐 Vue d'ensemble Mécanique

### Architecture du Système de Collecte

```
                    ┌─────────────────────────┐
                    │   ROSMASTER X3          │
                    │   (Jetson Nano + Base)  │
                    └────────────┬────────────┘
                                 │
                    ┌────────────┴────────────┐
                    │                         │
              [Bac Collecte Fixe]      [Système Servo]
              ├─ Structure: Aluminium  ├─ Servo Left: MG995
              ├─ Fixé devant robot     ├─ Servo Right: MG995
              ├─ Dimensions: 45×24×20cm └─ Articulation Y
              │                          
         [Paillette Gauche]          [Paillette Droite]
         ├─ Servo MG995              ├─ Servo MG995
         ├─ Angle: 0°-180°           ├─ Angle: 0°-180°
         ├─ Mouvement: Bas→Haut      ├─ Mouvement: Bas→Haut
         └─ Position OPEN: 0°         └─ Position OPEN: 0°
         └─ Position CLOSE: 180°      └─ Position CLOSE: 180°
```

### Mécanisme de Capture

```
[OPEN Position]          [CAPTURE Position]        [CLOSE Position]
Paillettes écartées      Paillettes se ferment    Paillettes fermées
      0°                       90° → 180°              180°
      
    ┌───┐                   ┌─┐                    │┌─┐│
    │   │                   │ │ CUBE                ││ ││
    │ □ │                   ├ ┤ ===                 │├─┤│
    │   │                   │ │                    └└─┘┘
    └───┘                   └─┘                    
```

---

## <a name="specs"></a>⚙️ Spécifications Techniques

### 1. Servos MG995

| Paramètre | Valeur |
|-----------|--------|
| **Modèle** | Servo Digital MG995 |
| **Type** | Servo standard |
| **Tension** | 4.8V - 7.2V |
| **Fréquence PWM** | 50 Hz |
| **Vitesse @ 4.8V** | 0.19 sec/60° |
| **Vitesse @ 6V** | 0.16 sec/60° |
| **Torque @ 4.8V** | 13 kg·cm |
| **Torque @ 6V** | 16 kg·cm |
| **Angle** | 0° - 180° |
| **Pulse Width OPEN** | 1.0 ms |
| **Pulse Width CENTER** | 1.5 ms |
| **Pulse Width CLOSE** | 2.0 ms |
| **Poids** | 55 g |
| **Dimensions** | 40.5 × 19.5 × 37 mm |

**À CONFIRMER:**
- [ ] Angles exacts pour OPEN/CLOSE?
- [ ] Force suffisante pour retenir cube 10×10cm?
- [ ] Timing de capture (en secondes)?

### 2. Bac de Collecte

| Aspect | Détail |
|--------|--------|
| **Configuration** | Bac FIXE devant robot |
| **Matériau** | Aluminium / Acier inoxydable |
| **Dimensions** | 45 cm (L) × 24.5 cm (l) × 20 cm (H) |
| **Poids** | ≈ 2 kg |
| **Capacité** | À déterminer (nb cubes 10×10×10cm) |
| **Points de montage** | 4x vis M5 sur ROSMaster X3 |
| **Paillettes** | 2x servo-moteurs MG995 |
| **Articulation** | Rotation axe Y (horizontale) |
| **Course paillettes** | 0-180° (OPEN → CLOSE) |

### 3. Cubes Déchets

| Type | Dimensions | Poids | Points |
|------|-----------|-------|--------|
| Ménagers | 10×10×10 cm | ~50g | 5 pts |
| Recyclables | 10×10×10 cm | ~50g | 10 pts |
| Dangereux | 10×10×10 cm | ~50g | 15 pts |

---

## <a name="cad"></a>🏗️ Modèle 3D CAO

### Fichiers STEP/STP

**Location:** `~/trc_ws/src/collection_design/cad_models/`

```
cad_models/
├── collection_mechanism.step          ← Assembly complet
├── bac_collecte.step                  ← Bac principal
├── paillette_left.step                ← Paillette gauche
├── paillette_right.step               ← Paillette droite
├── servo_mount_left.step              ← Support servo gauche
└── servo_mount_right.step             ← Support servo droit
```

### Logiciels Compatibles

- ✅ **FreeCAD** (Open Source)
- ✅ **Fusion 360** (Autodesk)
- ✅ **SolidWorks** (Dassault)
- ✅ **CATIA** (Dassault)
- ✅ **Inventor** (Autodesk)
- ✅ **Onshape** (Web-based)

### Structure d'Assembly

```
Collection_Gripper_Assembly
├── Bac_Collecte (BASE)
│   ├── Left_Paillette
│   │   ├── Servo_MG995_Left (actuator)
│   │   └── Mount_Bracket_Left
│   ├── Right_Paillette
│   │   ├── Servo_MG995_Right (actuator)
│   │   └── Mount_Bracket_Right
│   └── Fasteners (bolts, screws)
├── Connection_to_ROSMaster
│   └── Mounting_Interface
└── Cubes_de_déchets (test objects)
    ├── Cube_Menagers (blue)
    ├── Cube_Recyclables (green)
    └── Cube_Dangereux (red)
```

---

## <a name="conversion"></a>🔄 Conversion CAO → Simulation

### Étape 1: Export des Meshes STL

**Depuis FreeCAD:**
1. Ouvrir `collection_mechanism.step`
2. Pour chaque partie:
   - Select (Sélectionner)
   - File → Export as → STL
   - Format: ASCII STL
   - Save to: `meshes_collection/`

**Fichiers à exporter:**
```
meshes_collection/
├── bac_collecte.stl (ou box simple)
├── paillette_left.stl
├── paillette_right.stl
├── servo_mount_left.stl
└── servo_mount_right.stl
```

### Étape 2: Générer URDF

```bash
cd ~/trc_ws/src/collection_design
python3 ../../convert_step_to_urdf.py collection_mechanism.step
```

**Output:**
```
collection_mechanism.urdf
collection_mechanism_gazebo.yaml
meshes_collection/
├── bac_collecte.stl
├── paillette_left.stl
└── paillette_right.stl
```

### Étape 3: Créer Package ROS2

```bash
cd ~/trc_ws/src
ros2 pkg create --build-type ament_cmake collection_gripper

# Structure:
collection_gripper/
├── CMakeLists.txt
├── package.xml
├── urdf/
│   ├── collection_gripper.urdf
│   ├── collection_gripper.urdf.xacro
│   └── collection_gripper.gazebo
├── meshes/
│   ├── bac_collecte.stl
│   ├── paillette_left.stl
│   └── paillette_right.stl
├── launch/
│   ├── display.launch.py
│   └── gazebo.launch.py
└── config/
    └── gripper_control.yaml
```

---

## <a name="gazebo"></a>🎮 Intégration Gazebo

### 1. URDF avec Gazebo Plugins

**File: `collection_gripper.urdf.xacro`**

```xml
<?xml version="1.0"?>
<robot name="collection_gripper" xmlns:xacro="http://www.ros.org/wiki/xacro">
    
    <!-- Include meshes -->
    <xacro:property name="mesh_dir" value="package://collection_gripper/meshes"/>
    
    <!-- Base Link -->
    <link name="gripper_base">
        <inertial>
            <mass value="2.0"/>
            <inertia ixx="0.01" ixy="0" ixz="0" iyy="0.01" iyz="0" izz="0.01"/>
        </inertial>
        <visual>
            <geometry>
                <mesh filename="${mesh_dir}/bac_collecte.stl" scale="0.001 0.001 0.001"/>
            </geometry>
            <material name="base">
                <color rgba="0.8 0.8 0.8 1"/>
            </material>
        </visual>
        <collision>
            <geometry>
                <mesh filename="${mesh_dir}/bac_collecte.stl" scale="0.001 0.001 0.001"/>
            </geometry>
        </collision>
    </link>
    
    <!-- Left Paillette -->
    <link name="paillette_left">
        <inertial>
            <mass value="0.5"/>
            <inertia ixx="0.001" ixy="0" ixz="0" iyy="0.001" iyz="0" izz="0.001"/>
        </inertial>
        <visual>
            <geometry>
                <mesh filename="${mesh_dir}/paillette_left.stl" scale="0.001 0.001 0.001"/>
            </geometry>
            <material name="paillette">
                <color rgba="0.2 0.2 0.2 1"/>
            </material>
        </visual>
        <collision>
            <geometry>
                <mesh filename="${mesh_dir}/paillette_left.stl" scale="0.001 0.001 0.001"/>
            </geometry>
        </collision>
    </link>
    
    <!-- Right Paillette -->
    <link name="paillette_right">
        <inertial>
            <mass value="0.5"/>
            <inertia ixx="0.001" ixy="0" ixz="0" iyy="0.001" iyz="0" izz="0.001"/>
        </inertial>
        <visual>
            <geometry>
                <mesh filename="${mesh_dir}/paillette_right.stl" scale="0.001 0.001 0.001"/>
            </geometry>
            <material name="paillette">
                <color rgba="0.2 0.2 0.2 1"/>
            </material>
        </visual>
        <collision>
            <geometry>
                <mesh filename="${mesh_dir}/paillette_right.stl" scale="0.001 0.001 0.001"/>
            </geometry>
        </collision>
    </link>
    
    <!-- Joints -->
    
    <!-- Left Paillette Joint (Revolute - MG995) -->
    <joint name="paillette_left_joint" type="revolute">
        <parent link="gripper_base"/>
        <child link="paillette_left"/>
        <origin xyz="-0.05 0 0.1" rpy="0 0 0"/>
        <axis xyz="0 1 0"/>
        <limit lower="0" upper="3.14159" effort="13" velocity="1.0"/>
    </joint>
    
    <!-- Right Paillette Joint (Revolute - MG995) -->
    <joint name="paillette_right_joint" type="revolute">
        <parent link="gripper_base"/>
        <child link="paillette_right"/>
        <origin xyz="0.05 0 0.1" rpy="0 0 0"/>
        <axis xyz="0 1 0"/>
        <limit lower="0" upper="3.14159" effort="13" velocity="1.0"/>
    </joint>
    
    <!-- Gazebo Plugin for Joint States -->
    <gazebo>
        <plugin name="gazebo_ros_joint_state_publisher" filename="libgazebo_ros_joint_state_publisher.so">
            <ros>
                <namespace>/gripper</namespace>
            </ros>
            <update_rate>50</update_rate>
        </plugin>
    </gazebo>
    
</robot>
```

### 2. Launch File pour Gazebo

**File: `launch/gazebo.launch.py`**

```python
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import ExecuteProcess
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    pkg_share = get_package_share_directory('collection_gripper')
    urdf_file = os.path.join(pkg_share, 'urdf', 'collection_gripper.urdf')
    
    return LaunchDescription([
        # Spawn gripper model
        Node(
            package='gazebo_ros',
            executable='spawn_entity.py',
            arguments=[
                '-entity', 'collection_gripper',
                '-file', urdf_file,
                '-x', '0.15',
                '-y', '0',
                '-z', '0.1'
            ]
        ),
        
        # Joint state publisher
        Node(
            package='joint_state_publisher',
            executable='joint_state_publisher',
            name='joint_state_publisher'
        ),
        
        # RViz display (optional)
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            arguments=['-d', os.path.join(pkg_share, 'rviz', 'display.rviz')]
        ),
    ])
```

### 3. Test en Gazebo

```bash
# Terminal 1: Lancer Gazebo avec ROSMaster
ros2 launch sim_trc sim_trc_no_gpu.launch.py

# Terminal 2: Lancer gripper model
ros2 launch collection_gripper gazebo.launch.py

# Terminal 3: Tester servo commands
ros2 topic pub /gripper_command std_msgs/String "data: 'OPEN'"
sleep 1
ros2 topic pub /gripper_command std_msgs/String "data: 'CLOSE'"
```

---

## <a name="tests"></a>✅ Tests & Validation

### Test 1: Affichage du Model

```bash
ros2 launch collection_gripper display.launch.py
# RViz should show the gripper model
```

### Test 2: Simulation des Servos

```python
# test_servo_simulation.py
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64
import time

class ServoTester(Node):
    def __init__(self):
        super().__init__('servo_tester')
        
        self.left_pub = self.create_publisher(
            Float64,
            '/gripper/paillette_left_joint/command',
            10
        )
        self.right_pub = self.create_publisher(
            Float64,
            '/gripper/paillette_right_joint/command',
            10
        )
    
    def test_open_close(self):
        """Test open and close sequence"""
        
        # OPEN (0°)
        msg = Float64()
        msg.data = 0.0
        self.left_pub.publish(msg)
        self.right_pub.publish(msg)
        print("OPEN (0°)")
        time.sleep(1)
        
        # CLOSE (180° = 3.14159 radians)
        msg.data = 3.14159
        self.left_pub.publish(msg)
        self.right_pub.publish(msg)
        print("CLOSE (180°)")
        time.sleep(1)

def main(args=None):
    rclpy.init(args=args)
    node = ServoTester()
    node.test_open_close()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

### Test 3: Capture Cube (Simulation)

```bash
# Terminal 1: Gazebo
ros2 launch sim_trc sim_trc_no_gpu.launch.py

# Terminal 2: Gripper + Cube spawning
ros2 launch collection_gripper gazebo.launch.py
ros2 topic pub -1 /gazebo/spawn_entity rviz_common_msgs/srv/SpawnEntity "{name: 'test_cube', xml: '...', initial_pose: {position: {x: 0.3, y: 0, z: 0.5}}}"

# Terminal 3: Control sequence
ros2 topic pub /gripper_command std_msgs/String "data: 'OPEN'"
sleep 0.5
# [Robot moves forward]
sleep 1
ros2 topic pub /gripper_command std_msgs/String "data: 'CLOSE'"
sleep 0.5
# [Robot should hold cube]
```

### Checklist de Validation

- [ ] Model STEP charge correctement en FreeCAD
- [ ] STL meshes exportés et à bonne échelle
- [ ] URDF valide (parse without errors)
- [ ] Model affiche en RViz
- [ ] Model appears in Gazebo
- [ ] Joints se déplacent (0-180°)
- [ ] Servos répondent aux commandes
- [ ] Collision detection marche
- [ ] Cube peut être capturé
- [ ] Gripper retient le cube

---

## 📚 Ressources

- [URDF Documentation](http://wiki.ros.org/urdf)
- [Gazebo SDF Format](http://gazebosim.org/tutorials?tut=build_model)
- [Xacro Macros](http://wiki.ros.org/xacro)
- [ROS2 Joint State Publisher](https://index.ros.org/p/joint_state_publisher/)

---

**Status:** 📋 Documentation Template  
**À Faire:** Ajouter photos/screenshots du model CAO  
**À Confirmer:** Dimensions exactes et angles servo OPEN/CLOSE
