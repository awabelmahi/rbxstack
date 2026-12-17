--!strict
local Circuit = {}

Circuit.count = 3

-- A player's total advances only at the next beacon in the sequence.
function Circuit.nextBeacon(total: number): number
	return total % Circuit.count + 1
end

function Circuit.touch(total: number, beacon: number): number
	return if beacon == Circuit.nextBeacon(total) then total + 1 else total
end

return table.freeze(Circuit)
