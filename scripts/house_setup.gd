extends Node3D

## Applies toon materials and solid walkable collision to the imported house mesh.


func _ready() -> void:
	_setup_meshes(self)


func _setup_meshes(node: Node) -> void:
	if node is MeshInstance3D:
		_apply_toon(node)
		if not String(node.name).begins_with("NoCol_"):
			# Convex solids avoid one-sided trimesh faces that let the player
			# sink into floors and then freeze inside the mesh.
			node.create_convex_collision()
	for child in node.get_children():
		_setup_meshes(child)


func _apply_toon(mesh_instance: MeshInstance3D) -> void:
	var mesh := mesh_instance.mesh
	if mesh == null:
		return
	for surface_idx in mesh.get_surface_count():
		var material := mesh_instance.get_active_material(surface_idx)
		if material == null:
			material = StandardMaterial3D.new()
		elif material is StandardMaterial3D:
			material = material.duplicate()
		else:
			continue
		var std := material as StandardMaterial3D
		std.roughness = 1.0
		std.metallic = 0.0
		std.diffuse_mode = BaseMaterial3D.DIFFUSE_TOON
		std.specular_mode = BaseMaterial3D.SPECULAR_TOON
		mesh_instance.set_surface_override_material(surface_idx, std)
