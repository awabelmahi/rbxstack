--!strict
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Circuit = require(ReplicatedStorage.Shared.Circuit)

local positions = { Vector3.new(0, 0.5, -24), Vector3.new(21, 0.5, 12), Vector3.new(-21, 0.5, 12) }
local colors = { Color3.fromRGB(66, 239, 207), Color3.fromRGB(255, 188, 73), Color3.fromRGB(200, 144, 255) }
assert(#positions == Circuit.count, "mismatched layout")

for index, position in positions do
	local pad = Instance.new("Part")
	pad.Name = "Beacon" .. index
	pad.Size = Vector3.new(10, 1, 10)
	pad.Anchored = true
	pad.Material = Enum.Material.Neon
	pad.Position = position
	pad.Color = colors[index]
	pad.Parent = workspace

	local sign = Instance.new("BillboardGui")
	sign.Size = UDim2.fromOffset(64, 64)
	sign.StudsOffset = Vector3.new(0, 4, 0)
	sign.Parent = pad

	local number = Instance.new("TextLabel")
	number.Size = UDim2.fromScale(1, 1)
	number.BackgroundTransparency = 1
	number.Text = tostring(index)
	number.TextColor3 = Color3.new(1, 1, 1)
	number.TextStrokeTransparency = 0.2
	number.TextSize = 36
	number.Font = Enum.Font.GothamBold
	number.Parent = sign

	pad.Touched:Connect(function(hit)
		local character = hit.Parent
		if not character or not character:IsA("Model") then
			return
		end
		local player = Players:GetPlayerFromCharacter(character)
		local humanoid = character:FindFirstChildOfClass("Humanoid")
		local root = character:FindFirstChild("HumanoidRootPart")
		if not player or not humanoid or humanoid.Health <= 0 or not root or not root:IsA("BasePart") then
			return
		end
		if (root.Position - position).Magnitude > 10 then
			return
		end
		local total = player:GetAttribute("Beacons") or 0
		local updated = Circuit.touch(total, index)
		if updated ~= total then
			player:SetAttribute("Beacons", updated)
		end
	end)
end
