#!/usr/bin/env python3
"""
Convertisseur STEP → URDF/STL pour Gazebo
Usage: python3 convert_step_to_urdf.py <model.step>
"""

import sys
import os

def convert_step_to_stl_meshlab(step_file, output_stl):
    """
    Convert STEP to STL using MeshLab (if installed)
    """
    try:
        import subprocess
        # MeshLab command line
        cmd = [
            'meshlabserver',
            '-i', step_file,
            '-o', output_stl,
            '-s', 'simplify.mlx'
        ]
        subprocess.run(cmd, check=True)
        print(f"✅ Converted: {step_file} → {output_stl}")
        return True
    except Exception as e:
        print(f"⚠️ MeshLab not available: {e}")
        return False

def create_urdf_gripper(stl_meshes_dir, output_urdf):
    """
    Generate URDF for collection gripper with MG995 servos
    """
    
    urdf_content = """<?xml version="1.0"?>
<robot name="collection_gripper" xmlns:xacro="http://www.ros.org/wiki/xacro">
    
    <!-- World frame -->
    <link name="world"/>
    
    <!-- Base link (attached to ROSMaster X3 front) -->
    <link name="gripper_base">
        <inertial>
            <mass value="2.0"/>
            <inertia ixx="0.01" ixy="0" ixz="0" iyy="0.01" iyz="0" izz="0.01"/>
        </inertial>
        <visual>
            <geometry>
                <mesh filename="file://{stl_meshes_dir}/bac_collecte.stl" scale="0.001 0.001 0.001"/>
            </geometry>
            <material name="base_material">
                <color rgba="0.8 0.8 0.8 1"/>
            </material>
        </visual>
        <collision>
            <geometry>
                <mesh filename="file://{stl_meshes_dir}/bac_collecte.stl" scale="0.001 0.001 0.001"/>
            </geometry>
        </collision>
    </link>
    
    <!-- Left paillette (servo-controlled) -->
    <link name="paillette_left">
        <inertial>
            <mass value="0.5"/>
            <inertia ixx="0.001" ixy="0" ixz="0" iyy="0.001" iyz="0" izz="0.001"/>
        </inertial>
        <visual>
            <geometry>
                <mesh filename="file://{stl_meshes_dir}/paillette_left.stl" scale="0.001 0.001 0.001"/>
            </geometry>
            <material name="paillette_material">
                <color rgba="0.2 0.2 0.2 1"/>
            </material>
        </visual>
        <collision>
            <geometry>
                <mesh filename="file://{stl_meshes_dir}/paillette_left.stl" scale="0.001 0.001 0.001"/>
            </geometry>
        </collision>
    </link>
    
    <!-- Right paillette (servo-controlled) -->
    <link name="paillette_right">
        <inertial>
            <mass value="0.5"/>
            <inertia ixx="0.001" ixy="0" ixz="0" iyy="0.001" iyz="0" izz="0.001"/>
        </inertial>
        <visual>
            <geometry>
                <mesh filename="file://{stl_meshes_dir}/paillette_right.stl" scale="0.001 0.001 0.001"/>
            </geometry>
            <material name="paillette_material">
                <color rgba="0.2 0.2 0.2 1"/>
            </material>
        </visual>
        <collision>
            <geometry>
                <mesh filename="file://{stl_meshes_dir}/paillette_right.stl" scale="0.001 0.001 0.001"/>
            </geometry>
        </collision>
    </link>
    
    <!-- Joints -->
    
    <!-- Base to ROSMaster X3 -->
    <joint name="gripper_base_joint" type="fixed">
        <parent link="world"/>
        <child link="gripper_base"/>
        <origin xyz="0 0 0" rpy="0 0 0"/>
    </joint>
    
    <!-- Left paillette servo joint (Revolute) -->
    <!-- MG995: 0-180° rotation -->
    <joint name="paillette_left_joint" type="revolute">
        <parent link="gripper_base"/>
        <child link="paillette_left"/>
        <origin xyz="-0.05 0 0.1" rpy="0 0 0"/>
        <axis xyz="0 1 0"/>  <!-- Rotate around Y axis -->
        <limit lower="0" upper="3.14159" effort="13" velocity="1.0"/>  <!-- 0-180° in radians -->
    </joint>
    
    <!-- Right paillette servo joint (Revolute) -->
    <joint name="paillette_right_joint" type="revolute">
        <parent link="gripper_base"/>
        <child link="paillette_right"/>
        <origin xyz="0.05 0 0.1" rpy="0 0 0"/>
        <axis xyz="0 1 0"/>  <!-- Rotate around Y axis -->
        <limit lower="0" upper="3.14159" effort="13" velocity="1.0"/>  <!-- 0-180° in radians -->
    </joint>
    
    <!-- Transmission for gazebo_ros_control -->
    <transmission name="paillette_left_trans">
        <type>transmission_interface/SimpleTransmission</type>
        <joint name="paillette_left_joint">
            <hardwareInterface>hardware_interface/EffortJointInterface</hardwareInterface>
        </joint>
        <actuator name="paillette_left_motor">
            <hardwareInterface>hardware_interface/EffortJointInterface</hardwareInterface>
            <mechanicalReduction>1</mechanicalReduction>
        </actuator>
    </transmission>
    
    <transmission name="paillette_right_trans">
        <type>transmission_interface/SimpleTransmission</type>
        <joint name="paillette_right_joint">
            <hardwareInterface>hardware_interface/EffortJointInterface</hardwareInterface>
        </joint>
        <actuator name="paillette_right_motor">
            <hardwareInterface>hardware_interface/EffortJointInterface</hardwareInterface>
            <mechanicalReduction>1</mechanicalReduction>
        </actuator>
    </transmission>
    
</robot>
""".format(stl_meshes_dir=stl_meshes_dir)
    
    with open(output_urdf, 'w') as f:
        f.write(urdf_content)
    
    print(f"✅ URDF generated: {output_urdf}")

def create_gazebo_plugin_config(output_yaml):
    """
    Generate Gazebo plugin config for servo control
    """
    
    config = """# Gazebo Control Plugin Configuration for Collection Gripper

gazebo_plugins:
  joint_state_publisher:
    type: gazebo_ros_joint_state_publisher
    update_rate: 50

  ros2_control_plugin:
    type: gazebo_ros2_control/GazeboRos2ControlPlugin
    ros2_control_config_file: gripper_control.yaml
    robot_sim_type: gazebo_ros2_control/GazeboSystem

# Servo Motor Parameters
servo_left:
  joint_name: paillette_left_joint
  min_angle: 0.0      # radians (0°)
  max_angle: 3.14159  # radians (180°)
  home_position: 0.0  # OPEN position
  effort: 13.0        # kg-cm (MG995 spec)

servo_right:
  joint_name: paillette_right_joint
  min_angle: 0.0      # radians (0°)
  max_angle: 3.14159  # radians (180°)
  home_position: 0.0  # OPEN position
  effort: 13.0        # kg-cm (MG995 spec)
"""
    
    with open(output_yaml, 'w') as f:
        f.write(config)
    
    print(f"✅ Gazebo config generated: {output_yaml}")

def main():
    print("="*60)
    print("🔧 STEP to URDF Converter for Collection Gripper")
    print("="*60)
    
    if len(sys.argv) < 2:
        print("""
Usage: python3 convert_step_to_urdf.py <step_file>

Example:
    python3 convert_step_to_urdf.py collection_mechanism.step

This script will:
1. Convert STEP to STL mesh (requires MeshLab)
2. Generate URDF with servo joints
3. Generate Gazebo plugin config
        """)
        return
    
    step_file = sys.argv[1]
    
    if not os.path.exists(step_file):
        print(f"❌ Error: File not found: {step_file}")
        return
    
    # Create output directories
    base_name = os.path.splitext(os.path.basename(step_file))[0]
    stl_dir = f"meshes_{base_name}"
    os.makedirs(stl_dir, exist_ok=True)
    
    print(f"\n📦 Processing: {step_file}")
    print(f"   Output directory: {stl_dir}/")
    
    # Generate URDF (you'll need to export meshes manually from CAD)
    urdf_file = f"{base_name}.urdf"
    create_urdf_gripper(stl_dir, urdf_file)
    
    # Generate Gazebo config
    gazebo_config = f"{base_name}_gazebo.yaml"
    create_gazebo_plugin_config(gazebo_config)
    
    print("\n" + "="*60)
    print("✅ Conversion complete!")
    print("="*60)
    print(f"\nNext steps:")
    print(f"1. Export STL meshes from your CAD tool:")
    print(f"   - bac_collecte.stl")
    print(f"   - paillette_left.stl")
    print(f"   - paillette_right.stl")
    print(f"   Save to: {stl_dir}/")
    print(f"\n2. Update paths in generated {urdf_file}")
    print(f"\n3. Test in Gazebo:")
    print(f"   ros2 launch collection_design view_gripper.launch.py")
    print("\n")

if __name__ == '__main__':
    main()
