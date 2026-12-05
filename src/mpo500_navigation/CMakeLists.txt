cmake_minimum_required(VERSION 3.20)
project(mpo500_navigation)

find_package(ament_cmake REQUIRED)

install(DIRECTORY behavior_trees config launch maps rviz 
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
