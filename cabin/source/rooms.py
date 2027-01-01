# What each new room is made of: shared by the light bake and the packer.
G=dict(D='/home/claude/vr-parts-g/',O='/home/claude/cabin/out_g/',
 GROUPS=[['g_soffit_lights'],['g_spice_light','g_upper_light'],['g_strips','g_arch_lights'],['g_window_glass'],['g_lab_glow'],['g_flame_glow']],
 GAIN={'g_strips':.7,'g_arch_lights':.7,'g_lab_glow':.35,'g_flame_glow':1.5},PROXY={'g_lab_glow','g_flame_glow'},WINDOW=3,
 GREEB={'g_bolts','g_pipes','g_pipes2','g_cables','g_window_bolts','g_far_bolts','g_far_latches','g_arch_bolts','g_arch_handles','g_grate','g_hooks','g_rail','g_grate_irons','g_knobs','g_tap','g_pulls','g_strip_mounts','g_upper_handles','g_oven_bits','g_splash_bolts','g_booth_ribs','g_bracket'},
 SCREENS=['g_monitor_screen'],GLASS=['g_window_glass'],
 EYES=((-1.15,1.45,.2,2.1,.3,3.5),),PROBE=((9,6,11),(-1.16,.12,.30),(1.46,2.08,3.52)),CAM=(-.05,1.25,1.9),NEAR=.10)
L=dict(D='/home/claude/vr-parts-l/',O='/home/claude/cabin/out_l/',
 GROUPS=[['l_lamps','l_arch_lights','l_shelf_light'],['l_tank_light','l_bay_light'],['l_bars','l_pillar_light','l_cabinet_light'],['l_holo_glow','l_holo_ring','l_screen'],['l_jar_water','l_jar_light'],['l_door_glow']],
 GAIN={'l_lamps':.8,'l_shelf_light':.7,'l_screen':.10,'l_holo_ring':.5,'l_holo_glow':.5,'l_jar_water':.16,'l_door_glow':.35,'l_bars':.8},PROXY={'l_holo_glow','l_jar_water','l_door_glow'},WINDOW=-1,
 GREEB={'l_bolts','l_grates','l_pipes','l_pipes2','l_cables','l_arch_bolts','l_mounts','l_jar_bands','l_hazard','l_vine_hook','l_grate_pits'},
 SCREENS=['l_screen'],GLASS=['l_tank_glass','l_cabinet_glass','l_jar_glass'],
 EYES=((-2.6,2.5,.2,2.3,4.0,8.0),),PROBE=((11,6,10),(-2.68,.12,3.98),(2.58,2.36,8.16)),CAM=(.1,1.5,5.1),NEAR=3.82)
