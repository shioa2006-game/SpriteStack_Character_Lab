"use strict";
window.spriteStackLayouts ??= {};
window.spriteStackLayouts[new URL(".", document.currentScript.src).href] = {
  "camera": {
    "pitch_deg": 24,
    "pixels_per_unit": 1.5,
    "base_pivot": [
      32,
      57
    ]
  },
  "clips": {
    "breathe": {
      "rows": [
        "S",
        "SW",
        "W",
        "NW",
        "N",
        "NE",
        "E",
        "SE"
      ],
      "columns": 4,
      "cell": [
        88,
        88
      ],
      "anchor": [
        44,
        69
      ],
      "fps": 3
    },
    "walk": {
      "rows": [
        "S",
        "SW",
        "W",
        "NW",
        "N",
        "NE",
        "E",
        "SE"
      ],
      "columns": 6,
      "cell": [
        88,
        88
      ],
      "anchor": [
        44,
        69
      ],
      "fps": 7,
      "suggested_forward_per_frame_model_units": 1.25,
      "stance": {
        "L": [
          0,
          1,
          2,
          3
        ],
        "R": [
          3,
          4,
          5,
          0
        ]
      },
      "stopping_poses": [
        {
          "after_frame": 1,
          "support": "L",
          "root_delta_xyz": [
            0.0,
            0.6250000000000009,
            0.0
          ]
        },
        {
          "after_frame": 4,
          "support": "R",
          "root_delta_xyz": [
            0.0,
            0.625,
            0.0
          ]
        }
      ]
    },
    "attack": {
      "rows": [
        "S",
        "SW",
        "W",
        "NW",
        "N",
        "NE",
        "E",
        "SE"
      ],
      "columns": 10,
      "cell": [
        88,
        88
      ],
      "anchor": [
        44,
        69
      ],
      "durations_ms": [
        90,
        105,
        105,
        140,
        55,
        75,
        100,
        95,
        100,
        90
      ],
      "phase_names": [
        "guard",
        "draw",
        "coil",
        "hold",
        "sweep",
        "impact",
        "follow",
        "lower",
        "square",
        "guard"
      ]
    },
    "aim": {
      "rows": [
        "S",
        "SW",
        "W",
        "NW",
        "N",
        "NE",
        "E",
        "SE"
      ],
      "columns": 4,
      "cell": [
        88,
        88
      ],
      "anchor": [
        44,
        69
      ],
      "durations_ms": [
        110,
        130,
        170,
        230
      ],
      "phase_names": [
        "guard",
        "spread",
        "load",
        "sight_lane"
      ]
    },
    "launch": {
      "rows": [
        "S",
        "SW",
        "W",
        "NW",
        "N",
        "NE",
        "E",
        "SE"
      ],
      "columns": 4,
      "cell": [
        88,
        88
      ],
      "anchor": [
        44,
        69
      ],
      "durations_ms": [
        85,
        105,
        65,
        75
      ],
      "floor_advance_after_frame": [
        0,
        0,
        1.5,
        2.8
      ]
    },
    "sprint": {
      "rows": [
        "S",
        "SW",
        "W",
        "NW",
        "N",
        "NE",
        "E",
        "SE"
      ],
      "columns": 6,
      "cell": [
        88,
        88
      ],
      "anchor": [
        44,
        69
      ],
      "fps": 10,
      "suggested_forward_per_frame_model_units": 2.8
    },
    "brake": {
      "rows": [
        "S",
        "SW",
        "W",
        "NW",
        "N",
        "NE",
        "E",
        "SE"
      ],
      "columns": 6,
      "cell": [
        88,
        88
      ],
      "anchor": [
        44,
        69
      ],
      "durations_ms": [
        85,
        90,
        105,
        130,
        120,
        100
      ],
      "floor_advance_after_frame": [
        2.8,
        1.55,
        0.65,
        0,
        0,
        0
      ]
    },
    "collide": {
      "rows": [
        "S",
        "SW",
        "W",
        "NW",
        "N",
        "NE",
        "E",
        "SE"
      ],
      "columns": 6,
      "cell": [
        88,
        88
      ],
      "anchor": [
        44,
        69
      ],
      "durations_ms": [
        65,
        45,
        140,
        95,
        110,
        105
      ],
      "floor_advance_after_frame": [
        1.35,
        0,
        0,
        0,
        0,
        0
      ]
    },
    "dizzy": {
      "rows": [
        "S",
        "SW",
        "W",
        "NW",
        "N",
        "NE",
        "E",
        "SE"
      ],
      "columns": 7,
      "cell": [
        88,
        88
      ],
      "anchor": [
        44,
        69
      ],
      "durations_ms": [
        155,
        145,
        165,
        135,
        145,
        175,
        150
      ]
    },
    "recover": {
      "rows": [
        "S",
        "SW",
        "W",
        "NW",
        "N",
        "NE",
        "E",
        "SE"
      ],
      "columns": 6,
      "cell": [
        88,
        88
      ],
      "anchor": [
        44,
        69
      ],
      "durations_ms": [
        100,
        90,
        80,
        85,
        130,
        140
      ]
    }
  }
};
