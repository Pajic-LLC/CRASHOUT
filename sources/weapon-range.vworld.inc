component c9000000-0000-4000-8000-00000004d470 1 "WeaponRangeState" fields 8 1 integer "loaded" 2 integer "reserve" 3 integer "phase" 4 integer "ticks_remaining" 5 bool "trigger_held" 6 integer "shots" 7 integer "reloads" 8 integer "empty_presses"
entity c9000000-0000-4000-8000-00000004d471 none state c9000000-0000-4000-8000-00000004d470 1 8 1 integer 8 2 integer 16 3 integer 0 4 integer 0 5 bool 0 6 integer 0 7 integer 0 8 integer 0
component c9000000-0000-4000-8000-00000004d473 1 "WeaponRangeTarget" fields 1 1 integer "hits"
resource c9000000-0000-4000-8000-00000004d475
resource c9000000-0000-4000-8000-00000004d476
resource c9000000-0000-4000-8000-00000004d477
resource c9000000-0000-4000-8000-00000004d478
resource c9000000-0000-4000-8000-00000004d479
entity c9000000-0000-4000-8000-00000004d472 spatial -5 1.58 6 1 rigid_box static .55 .40 .045 0 0 0 0 0 0 .7 0 discrete solid resource render_mesh c9000000-0000-4000-8000-00000004d475 resource render_material c9000000-0000-4000-8000-00000004d477 state c9000000-0000-4000-8000-00000004d473 1 1 1 integer 0
entity c9000000-0000-4000-8000-00000004d474 spatial -5 -2 6 1 resource render_mesh c9000000-0000-4000-8000-00000004d476 resource render_material c9000000-0000-4000-8000-00000004d478
entity c9000000-0000-4000-8000-00000004d47a spatial -5 .59 6 1 rigid_box static .07 .59 .06 0 0 0 0 0 0 .7 0 discrete solid resource render_mesh c9000000-0000-4000-8000-00000004d479 resource render_material c9000000-0000-4000-8000-00000004d477
