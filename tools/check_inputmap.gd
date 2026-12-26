extends SceneTree

func _init() -> void:
	for action in ["move_forward", "move_back", "move_left", "move_right", "jump", "ui_cancel"]:
		print("ACTION ", action, " exists=", InputMap.has_action(action))
		if InputMap.has_action(action):
			for event in InputMap.action_get_events(action):
				print("  event=", event, " as_text=", event.as_text())
	print("W_pressed_action=", InputMap.event_is_action(InputEventKey.new(), "move_forward"))
	var key := InputEventKey.new()
	key.physical_keycode = KEY_W
	key.pressed = true
	print("W_event_matches=", InputMap.event_is_action(key, "move_forward"))
	quit(0)
