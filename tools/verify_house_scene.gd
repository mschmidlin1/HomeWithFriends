extends SceneTree

func _init() -> void:
	call_deferred("_run")


func _run() -> void:
	var packed := load("res://scenes/main.tscn")
	if packed == null:
		push_error("Failed to load main.tscn")
		quit(1)
		return
	var main: Node = packed.instantiate()
	root.add_child(main)
	await process_frame
	await process_frame
	var house := main.get_node_or_null("House")
	var player := main.get_node_or_null("Player") as CharacterBody3D
	if house == null or player == null:
		push_error("House or Player missing from main scene")
		quit(1)
		return
	var meshes := house.find_children("*", "MeshInstance3D", true, false)
	var bodies := house.find_children("*", "StaticBody3D", true, false)
	print("HOUSE_MESHES=", meshes.size())
	print("HOUSE_BODIES=", bodies.size())
	print("PLAYER_POS=", player.global_position)
	print("PLAYER_FORWARD=", -player.global_transform.basis.z)
	if meshes.size() < 100:
		push_error("House mesh count is unexpectedly low")
		quit(1)
		return
	if bodies.size() < 50:
		push_error("House collision bodies were not generated")
		quit(1)
		return
	if player.global_position.z > -2.5 or player.global_position.z < -4.4:
		push_error("Player is not near the front entrance")
		quit(1)
		return
	print("VERIFY_OK")
	quit(0)
