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
        96,
        96
      ],
      "anchor": [
        48,
        73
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
        96,
        96
      ],
      "anchor": [
        48,
        73
      ],
      "fps": 6,
      "suggested_forward_per_frame_model_units": 1.15,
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
            1.7763568394002505e-15,
            0.5749999999999993,
            -1.7763568394002505e-15
          ]
        },
        {
          "after_frame": 4,
          "support": "R",
          "root_delta_xyz": [
            -1.7763568394002505e-15,
            0.5749999999999993,
            -1.7763568394002505e-15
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
        96,
        96
      ],
      "anchor": [
        48,
        73
      ],
      "durations_ms": [
        80,
        120,
        125,
        150,
        140,
        55,
        105,
        150,
        110,
        85
      ],
      "phase_names": [
        "guard",
        "brace",
        "raise",
        "rear",
        "hold",
        "drop",
        "slam",
        "settle",
        "recover",
        "guard"
      ]
    },
    "flip": {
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
      "columns": 11,
      "cell": [
        96,
        96
      ],
      "anchor": [
        48,
        73
      ],
      "durations_ms": [
        85,
        105,
        125,
        105,
        85,
        70,
        65,
        80,
        105,
        115,
        100
      ],
      "phase_names": [
        "brace",
        "rock",
        "tip",
        "leave_feet",
        "catch_rim",
        "pivot",
        "over_center",
        "land_back",
        "rebound",
        "settle",
        "exposed"
      ]
    },
    "struggle": {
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
        96,
        96
      ],
      "anchor": [
        48,
        73
      ],
      "fps": 5
    },
    "right": {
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
      "columns": 12,
      "cell": [
        96,
        96
      ],
      "anchor": [
        48,
        73
      ],
      "durations_ms": [
        95,
        130,
        160,
        150,
        110,
        85,
        80,
        75,
        90,
        100,
        140,
        95
      ],
      "phase_names": [
        "exposed",
        "reach",
        "brace_cheek",
        "counterrock",
        "heave",
        "pivot",
        "catch_rim",
        "reach_floor",
        "plant",
        "settle_weight",
        "steady",
        "guard"
      ]
    }
  }
};
