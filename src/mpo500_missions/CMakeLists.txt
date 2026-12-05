cmake_minimum_required(VERSION 3.20)
project(mpo500_missions)

find_package(ament_cmake REQUIRED)

install(DIRECTORY config
  DESTINATION share/${PROJECT_NAME}
)

install(PROGRAMS
  scripts/nav_through_poses_client.py
  DESTINATION lib/${PROJECT_NAME}
)

ament_package()
