extends SceneTree

func _init() -> void:
	call_deferred("_run")


func _run() -> void:
	var packed := load("res://assets/models/colonial_house.glb")
	if packed == null:
		push_error("Failed to load colonial_house.glb")
		quit(1)
		return
	var house: Node = packed.instantiate()
	root.add_child(house)
	await process_frame
	var meshes := house.find_children("*", "MeshInstance3D", true, false)
	print("HOUSE_ROOT=", house.name, " TYPE=", house.get_class())
	print("MESH_COUNT=", meshes.size())
	var aabb := AABB()
	var first := true
	var lowest_name := ""
	var lowest_y := INF
	for mesh in meshes:
		var mi := mesh as MeshInstance3D
		var local_aabb := mi.get_aabb()
		var xf := mi.global_transform
		for i in 8:
			var corner := xf * local_aabb.get_endpoint(i)
			if first:
				aabb = AABB(corner, Vector3.ZERO)
				first = false
			else:
				aabb = aabb.expand(corner)
			if corner.y < lowest_y:
				lowest_y = corner.y
				lowest_name = String(mi.name)
	print("AABB_POS=", aabb.position)
	print("AABB_SIZE=", aabb.size)
	print("AABB_END=", aabb.end)
	print("LOWEST=", lowest_name, " Y=", lowest_y)
	for probe_name in ["PorchFloor", "Floor_1", "ExtFront1_0", "MainStair_ramp", "RoofFront", "Column0"]:
		var node := house.find_child(probe_name, true, false)
		if node is Node3D:
			print("PROBE ", probe_name, " POS=", (node as Node3D).global_position)
		else:
			print("PROBE ", probe_name, " MISSING")
	quit(0)
