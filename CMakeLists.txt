cmake_minimum_required(VERSION 3.20)
project(TGMRecomp VERSION 0.1.1 LANGUAGES C CXX)
file(STRINGS "${CMAKE_CURRENT_SOURCE_DIR}/VERSION" TGM_PLAYER_VERSION LIMIT_COUNT 1)
include(CTest)
set(CMAKE_C_STANDARD 11)
set(CMAKE_CXX_STANDARD 17)
set(SONYZN2_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/sonyzn2" CACHE PATH "Pinned ZN-2 engine")
set(RECOMP_UI_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/recomp-ui" CACHE PATH "Pinned recomp-ui")
if(NOT PSXRECOMP_ROOT)
    set(PSXRECOMP_ROOT "${SONYZN2_ROOT}/external/psxrecomp")
endif()
set(PSXRECOMP_BIOS_STEMS COH3002C CACHE STRING "COH-3002C original firmware")
set(PSXRECOMP_BIOS_PROFILE "${SONYZN2_ROOT}/bios/COH3002C.toml" CACHE FILEPATH "BIOS profile")
set(PSXRECOMP_BIOS_GENERATED_DIR "${CMAKE_CURRENT_SOURCE_DIR}/generated/bios" CACHE PATH "Private generated BIOS")
set(TGM_NATIVE_MODULES_C "${CMAKE_CURRENT_SOURCE_DIR}/generated/native/overlays_static.c"
    CACHE FILEPATH "Private content-guarded native BIOS/game modules")
add_subdirectory("${SONYZN2_ROOT}" sonyzn2-build)
include("${SONYZN2_ROOT}/cmake/sonyzn2-runtime.cmake")
sonyzn2_add_runtime(tgm-runtime
    GAME_OVERLAY_STATIC_C "${TGM_NATIVE_MODULES_C}"
    WINDOW_TITLE "Tetris: The Grand Master" EXE_NAME TGMRecomp
    GAME_VERSION "${TGM_PLAYER_VERSION}" DEBUG_PORT 4592
    DEFAULT_GAME_CONFIG_PATH "game.toml" PRELOADED_MODS_DIR NONE
    EXCLUDE_BUILTIN_MODS psx.enhancement.cd-speed psx.enhancement.fast-loading
        psx.enhancement.8mb-ram)
target_compile_definitions(tgm-runtime PRIVATE PSX_BOARD_GAME_ENTRY_PC=0x80010008u
    PSX_BOARD_LLE_STATE_RESTORE=1
    "PSX_BOARD_GAME_ID=\"tgmj\"" "PSX_BOARD_GAME_NAME=\"Tetris: The Grand Master\"")
add_custom_command(TARGET tgm-runtime POST_BUILD
    COMMAND "${CMAKE_COMMAND}" -E copy_if_different
        "${CMAKE_CURRENT_SOURCE_DIR}/game.toml" "$<TARGET_FILE_DIR:tgm-runtime>/game.toml"
    COMMAND "${CMAKE_COMMAND}" -E copy_if_different
        "${CMAKE_CURRENT_SOURCE_DIR}/board.toml" "$<TARGET_FILE_DIR:tgm-runtime>/board.toml"
    COMMAND "${CMAKE_COMMAND}" -E copy_if_different
        "${CMAKE_CURRENT_BINARY_DIR}/sonyzn2-build/sonyzn2-board.json"
        "$<TARGET_FILE_DIR:tgm-runtime>/sonyzn2-board.json"
    VERBATIM)
