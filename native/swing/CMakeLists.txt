cmake_minimum_required(VERSION 3.16)
project(quest_swing_physics LANGUAGES CXX)

add_library(quest_swing_physics src/swing_physics.cpp)
target_include_directories(quest_swing_physics PUBLIC include)
target_compile_features(quest_swing_physics PUBLIC cxx_std_17)
target_compile_options(quest_swing_physics PRIVATE -Wall -Wextra -Wpedantic)

add_executable(swing_physics_test tests/swing_physics_test.cpp)
target_link_libraries(swing_physics_test PRIVATE quest_swing_physics)

enable_testing()
add_test(NAME swing_physics_test COMMAND swing_physics_test)
