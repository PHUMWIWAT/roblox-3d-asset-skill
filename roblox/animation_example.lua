--!strict
-- Script (server) inside a rigged model imported with its animation.
-- Set the model's AnimationId attribute to the published animation, e.g. "rbxassetid://123".
-- An animation that only lives in the place file plays in Studio but not in a live game.

local model = script.Parent
local animationId = model:GetAttribute("AnimationId")
assert(typeof(animationId) == "string", `{model:GetFullName()} needs an AnimationId attribute`)

local controller: Instance? = model:FindFirstChildOfClass("Humanoid")
	or model:FindFirstChildOfClass("AnimationController")
if not controller then
	local created = Instance.new("AnimationController")
	created.Parent = model
	controller = created
end

local animator = controller:FindFirstChildOfClass("Animator")
if not animator then
	local created = Instance.new("Animator")
	created.Parent = controller
	animator = created
end

local animation = Instance.new("Animation")
animation.AnimationId = animationId

local track = (animator :: Animator):LoadAnimation(animation)
track.Looped = true
track:Play()
