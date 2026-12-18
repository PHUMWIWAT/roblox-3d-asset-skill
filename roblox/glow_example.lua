--!strict
-- LocalScript in StarterPlayerScripts. Tag a model "Glow"; every SurfaceAppearance inside it pulses.
-- Optional attributes on the model: GlowMin, GlowMax (EmissiveStrength) and GlowPeriod (seconds).
-- Runs on the client because the effect is visual only and needs no replication.

local CollectionService = game:GetService("CollectionService")
local TweenService = game:GetService("TweenService")

local TAG = "Glow"
local playing: { [Instance]: { Tween } } = {}

local function startGlow(model: Instance)
	local low = model:GetAttribute("GlowMin") or 0.5
	local high = model:GetAttribute("GlowMax") or 3
	local period = model:GetAttribute("GlowPeriod") or 2
	local info = TweenInfo.new(period / 2, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true)

	local tweens = {}
	for _, item in model:GetDescendants() do
		if item:IsA("SurfaceAppearance") then
			item.EmissiveStrength = low
			local tween = TweenService:Create(item, info, { EmissiveStrength = high })
			tween:Play()
			table.insert(tweens, tween)
		end
	end
	if #tweens == 0 then
		warn(`{model:GetFullName()} is tagged {TAG} but has no SurfaceAppearance to glow`)
	end
	playing[model] = tweens
end

local function stopGlow(model: Instance)
	for _, tween in playing[model] or {} do
		tween:Cancel()
	end
	playing[model] = nil
end

CollectionService:GetInstanceAddedSignal(TAG):Connect(startGlow)
CollectionService:GetInstanceRemovedSignal(TAG):Connect(stopGlow)
for _, model in CollectionService:GetTagged(TAG) do
	startGlow(model)
end
