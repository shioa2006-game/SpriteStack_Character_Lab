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
        64,
        64
      ],
      "anchor": [
        32,
        57
      ],
      "fps": 9,
      "suggested_forward_per_frame_model_units": 1.406,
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
            0.3599999999999999,
            1.1229999999999998,
            2.220446049250313e-16
          ]
        },
        {
          "after_frame": 5,
          "support": "R",
          "root_delta_xyz": [
            -0.3599999999999999,
            0.01100000000000012,
            2.220446049250313e-16
          ]
        }
      ]
    },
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
        64,
        64
      ],
      "anchor": [
        32,
        57
      ],
      "fps": 3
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
      "columns": 8,
      "cell": [
        72,
        72
      ],
      "anchor": [
        36,
        61
      ],
      "fps": 10,
      "durations_ms": [
        50,
        65,
        105,
        45,
        75,
        70,
        75,
        45
      ],
      "phase_names": [
        "ready",
        "coil",
        "pull back",
        "swing",
        "strike",
        "follow through",
        "recover",
        "ready"
      ]
    }
  }
};
