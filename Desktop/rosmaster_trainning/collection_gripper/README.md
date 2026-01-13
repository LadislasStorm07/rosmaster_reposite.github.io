# Collection Gripper Package

Système de collecte pour ROSMaster X3 - TRC 2025

## Structure

```
collection_gripper/
├── urdf/                     # Robot description files
│   ├── collection_gripper.urdf       # Compiled URDF
│   └── collection_gripper.urdf.xacro # Xacro source template
├── meshes/                   # 3D models (STL files)
│   ├── bac_collecte.stl      # Main collection bin
│   ├── paillette_left.stl    # Left paddle/gripper arm
│   └── paillette_right.stl   # Right paddle/gripper arm
├── cad_models/              # Source CAD files
│   └── collection_mechanism.step    # Full assembly (to add)
├── launch/
│   ├── display.launch.py    # RViz visualization
│   └── gazebo.launch.py     # Gazebo simulation
├── config/
│   └── gripper_control.yaml # Servo and capture parameters
├── rviz/
│   └── display.rviz         # RViz configuration
├── package.xml              # ROS2 package metadata
└── CMakeLists.txt           # CMake build configuration
```

## Quick Start

### 1. Ajouter tes fichiers CAO

Place ton fichier STEP dans:
```bash
collection_gripper/cad_models/collection_mechanism.step
```

### 2. Exporter les meshes STL

Ouvre le fichier STEP dans FreeCAD:
```bash
freecad collection_gripper/cad_models/collection_mechanism.step
```

Pour chaque partie (bac, paillette gauche, paillette droite):
- Sélectionner la partie dans l'arborescence
- File → Export As → STL
- Sauvegarder dans `collection_gripper/meshes/`

Fichiers attendus:
- `bac_collecte.stl`
- `paillette_left.stl`
- `paillette_right.stl`

### 3. Mettre à jour l'URDF

Remplace les géométries `<box>` par les `<mesh>` dans:
```bash
collection_gripper/urdf/collection_gripper.urdf.xacro
```

Exemple:
```xml
<geometry>
    <mesh filename="package://collection_gripper/meshes/bac_collecte.stl" scale="0.001 0.001 0.001"/>
</geometry>
```

### 4. Visualiser en RViz

```bash
ros2 launch collection_gripper display.launch.py
```

### 5. Simuler en Gazebo

```bash
# Terminal 1: Lancer Gazebo avec ROSMaster
ros2 launch sim_trc sim_trc_no_gpu.launch.py

# Terminal 2: Charger le gripper
ros2 launch collection_gripper gazebo.launch.py
```

## Configuration

Voir `config/gripper_control.yaml` pour:
- GPIO pins des servos (à confirmer)
- Angles OPEN/CLOSE
- Paramètres de capture
- Dimensions du bac

## À CONFIRMER ⚠️

- [ ] GPIO pins pour servo_left et servo_right
- [ ] Angles exacts pour OPEN (0°?) et CLOSE (180°?)
- [ ] Capacité maximale du bac (nombre de cubes)
- [ ] Dimensions exactes du bac si différentes de 45×24.5×20 cm

## Liens Utiles

- [URDF Documentation](http://wiki.ros.org/urdf)
- [Gazebo Model Database](http://gazebosim.org/models)
- [MG995 Servo Specifications](COLLECTION_SYSTEM_SPECS.md)

---

**Status:** 📁 Structure prête pour import CAO  
**Action:** Ajoute tes fichiers STEP et STL
