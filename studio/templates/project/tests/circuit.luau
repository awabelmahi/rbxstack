--!strict
local Circuit = require("../src/shared/Circuit")

local total = 0
for lap = 0, 9 do
	assert(total == lap * 3, "lap count diverged")
	assert(Circuit.touch(total, 2) == total, "skipped a beacon")
	assert(Circuit.touch(total, 0) == total, "invalid beacon accepted")
	for beacon = 1, 3 do
		assert(Circuit.nextBeacon(total) == beacon, "wrong next beacon")
		total = Circuit.touch(total, beacon)
		assert(Circuit.touch(total, beacon) == total, "duplicate contact advanced a lap")
	end
end
assert(total == 30 and Circuit.nextBeacon(total) == 1, "lap did not wrap")
print("Circuit passed")
