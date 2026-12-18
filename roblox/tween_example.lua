--!strict
-- LocalScript in StarterPlayerScripts. Swings one part of a tagged model back and forth about a hinge.
-- Tag the model "Swing" and set attributes on it:
--   SwingPart (string)  name of the MeshPart that moves, e.g. "handle"
--   SwingAngle (number) degrees either side of rest, default 30
--   SwingPeriod (number) seconds for a full swing, default 2
-- Add an Attachment named "Hinge" to the moving part, placed on the hinge with its X axis along it.
-- The moving part must be Anchored; it is moved with PivotTo, not physics.

local CollectionService = game:GetService("CollectionService")
local TweenService = game:GetService("TweenService")

local TAG = "Swing"

local function startSwing(model: Instance)
	local partName = model:GetAttribute("SwingPart")
	local part = if typeof(partName) == "string" then model:FindFirstChild(partName, true) else nil
	local hinge = part and part:FindFirstChild("Hinge")
	if not (part and part:IsA("BasePart") and hinge and hinge:IsA("Attachment")) then
		warn(`{model:GetFullName()}: needs SwingPart naming a part with a "Hinge" attachment`)
		return
	end

	local angle = math.rad(model:GetAttribute("SwingAngle") or 30)
	local period = model:GetAttribute("SwingPeriod") or 2
	local hingeAtRest = hinge.WorldCFrame
	local partFromHinge = hingeAtRest:ToObjectSpace(part.CFrame)

	local driver = Instance.new("NumberValue")
	driver.Value = -angle
	driver.Changed:Connect(function(value: number)
		part.CFrame = hingeAtRest * CFrame.Angles(value, 0, 0) * partFromHinge
	end)

	local info = TweenInfo.new(period / 2, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true)
	TweenService:Create(driver, info, { Value = angle }):Play()
	driver.Parent = part
end

CollectionService:GetInstanceAddedSignal(TAG):Connect(startSwing)
for _, model in CollectionService:GetTagged(TAG) do
	startSwing(model)
end
