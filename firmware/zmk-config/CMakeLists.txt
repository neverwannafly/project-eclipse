# Project Eclipse 42 - animated OLED status screen (ZMK module)
if(CONFIG_ECLIPSE_OLED)
  zephyr_library()
  # ZMK's own headers (zmk/display.h, zmk/keymap.h, ...) live in zmk/app/include
  zephyr_library_include_directories(${CMAKE_SOURCE_DIR}/include)
  zephyr_library_include_directories(src)
  zephyr_library_sources(
    src/eclipse_status_screen.c
    src/eclipse_compose.c
  )
  # only link the frames this half actually shows (saves ~12 KB flash)
  if(CONFIG_ECLIPSE_OLED_ART_PLANET)
    zephyr_library_sources(src/art/planet_frames.c)
  else()
    zephyr_library_sources(src/art/rocket_frames.c)
  endif()
endif()
