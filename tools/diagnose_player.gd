extends SceneTree

func _init() -> void:
	call_deferred("_run")


func _run() -> void:
	var packed := load("res://scenes/main.tscn")
	var main: Node = packed.instantiate()
	root.add_child(main)
	for i in 20:
		await physics_frame
	var player := main.get_node("Player") as CharacterBody3D
	var script: Script = player.get_script()
	print("PLAYER_SCRIPT=", script.resource_path if script else "NONE")
	print("PLAYER_POS=", player.global_position)
	print("ON_FLOOR=", player.is_on_floor(), " ON_WALL=", player.is_on_wall())
	var space := player.get_world_3d().direct_space_state
	var ray := PhysicsRayQueryParameters3D.create(player.global_position, player.global_position + Vector3(0, -3, 0))
	print("RAY_HIT=", space.intersect_ray(ray))
	var before := player.global_position
	player.velocity = Vector3(0, 0, 5)
	player.move_and_slide()
	print("MOVE_BEFORE=", before)
	print("MOVE_AFTER=", player.global_position)
	print("SLIDES=", player.get_slide_collision_count())
	quit(0)
