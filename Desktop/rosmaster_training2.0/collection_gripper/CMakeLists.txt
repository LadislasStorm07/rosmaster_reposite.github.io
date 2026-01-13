cmake_minimum_required(VERSION 3.8)
project(collection_gripper)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

find_package(ament_cmake REQUIRED)

# Install URDF, launch files, and configs
install(
  DIRECTORY urdf launch config rviz meshes cad_models
  DESTINATION share/${PROJECT_NAME}/
)

ament_package()
