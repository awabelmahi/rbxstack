--!strict
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Circuit = require(ReplicatedStorage.Shared.Circuit)
local player = Players.LocalPlayer

local gui = Instance.new("ScreenGui")
gui.ResetOnSpawn = false
gui.Name = "CircuitHUD"

local label = Instance.new("TextLabel")
label.AnchorPoint = Vector2.new(0.5, 0)
label.Position = UDim2.new(0.5, 0, 0, 12)
label.Size = UDim2.fromOffset(270, 44)
label.BackgroundColor3 = Color3.fromRGB(14, 23, 44)
label.TextColor3 = Color3.new(1, 1, 1)
label.Font = Enum.Font.GothamBold
label.TextSize = 17
label.Parent = gui
Instance.new("UICorner").Parent = label
gui.Parent = player:WaitForChild("PlayerGui")

local function refresh()
	local total = player:GetAttribute("Beacons") or 0
	label.Text =
		string.format("Run to pad %d    |    Laps %d", Circuit.nextBeacon(total), math.floor(total / Circuit.count))
end

player:GetAttributeChangedSignal("Beacons"):Connect(refresh)
refresh()
