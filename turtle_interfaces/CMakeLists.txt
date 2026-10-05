cmake_minimum_required(VERSION 3.20)
project(turtle_interfaces)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# find dependencies
find_package(ament_cmake REQUIRED)
# find_package(<dependency> REQUIRED)



########### Begin from NOTES #########################
# Add in the CMake code that generates ROS interfaces
find_package(rosidl_default_generators REQUIRED)

# If any of your interfaces depend on another interface file
# (For example assume you are using a geometry_msgs/msg/Twist)
# Then you must first find the dependency with find_package (e.g.)
find_package(geometry_msgs REQUIRED)

# Tell Cmake what files to generate interface definitions for
rosidl_generate_interfaces(${PROJECT_NAME}
     #"msg/MessageType.msg" # Whatever message file you've defined
     "srv/LoadWaypoints.srv" # Whatever service file you've defined
     # and continue for all the interface files
     DEPENDENCIES geometry_msgs # in this example we depend on geometry_msgs
     )
# Export a dependency on the ros_idl_runtime
ament_export_dependencies(rosidl_default_runtime)
########### End from NOTES #########################





if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  set(ament_cmake_copyright_FOUND TRUE)
  set(ament_cmake_cpplint_FOUND TRUE)
  ament_lint_auto_find_test_dependencies()
endif()

ament_package()
