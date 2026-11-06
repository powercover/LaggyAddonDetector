local _, ns = ...

-- The logo in the game, alive: a calm trace sweeping while all is well, and the spike only when the
-- slow frame watch has really logged one, so red always means something.
--
-- These are flipbooks, which the game's engine plays: no addon code runs per frame, and a hidden one
-- doesn't play. With the setting off, or if the game can't play them, the still logo stays.

local Utils = ns.Utils
local Logo = {}
ns.Logo = Logo

-- The shape of the sheets, as tools/make_icon.py draws them.
local MEDIA = "Interface\\AddOns\\LaggyAddonDetector\\Media\\"
local ROWS, COLUMNS, FRAMES = 4, 8, 32
local CALM_SECONDS, SPIKE_SECONDS = 2.56, 3.2

local logos = {}

local function Book(logo, file, seconds)
	local texture = logo.frame:CreateTexture(nil, "ARTWORK")
	texture:SetTexture(MEDIA .. file)
	texture:SetAllPoints(logo.still)
	texture:Hide()
	local group = texture:CreateAnimationGroup()
	local book = group:CreateAnimation("FlipBook")
	book:SetFlipBookRows(ROWS)
	book:SetFlipBookColumns(COLUMNS)
	book:SetFlipBookFrames(FRAMES)
	book:SetDuration(seconds)
	return texture, group
end

-- The sheets load only once they're wanted. Nil if this game can't play a flipbook.
local function Ready(logo)
	if logo.ready == nil then
		logo.ready = pcall(function()
			logo.calm, logo.calmGroup = Book(logo, "LogoCalm", CALM_SECONDS)
			logo.calmGroup:SetLooping("REPEAT")
			logo.spike, logo.spikeGroup = Book(logo, "LogoSpike", SPIKE_SECONDS)
		end)
		if logo.ready then
			logo.spikeGroup:SetScript("OnFinished", function()
				Logo.Sync(logo)
			end)
		end
	end
	return logo.ready
end

local function Tint(logo)
	local shade = logo.shade or 1
	logo.still:SetVertexColor(shade, shade, shade)
	if logo.ready then
		logo.calm:SetVertexColor(shade, shade, shade)
		logo.spike:SetVertexColor(shade, shade, shade)
	end
end

-- Puts the logo right: moving and calm, or still. A spike that's playing is left to finish.
function Logo.Sync(logo)
	if ns.db and ns.db.logoMotion and Ready(logo) then
		if logo.spikeGroup:IsPlaying() then
			return
		end
		logo.still:Hide()
		logo.spike:Hide()
		logo.calm:Show()
		if not logo.calmGroup:IsPlaying() then
			logo.calmGroup:Play()
		end
		Tint(logo)
	else
		if logo.ready then
			logo.calmGroup:Stop()
			logo.spikeGroup:Stop()
			logo.calm:Hide()
			logo.spike:Hide()
		end
		logo.still:Show()
	end
end

-- The logo on `frame`. Anchor it by logo.still, which holds its place even while the sheets show.
function Logo.New(frame, size)
	local still = frame:CreateTexture(nil, "ARTWORK")
	still:SetTexture(Utils.ICON)
	if size then
		still:SetSize(size, size)
	end
	local logo = { frame = frame, still = still }
	logos[#logos + 1] = logo
	frame:HookScript("OnShow", function()
		Logo.Sync(logo)
	end)
	Logo.Sync(logo)
	return logo
end

-- Pressed, a logo darkens a little.
function Logo.SetShade(logo, shade)
	logo.shade = shade
	Tint(logo)
end

function Logo.Apply()
	for _, logo in ipairs(logos) do
		Logo.Sync(logo)
	end
end

-- Plays the spike once. Only logos on screen play it: a window opened later shouldn't show an old
-- slow frame. False if the logo isn't moving.
function Logo.PlaySpike()
	if not (ns.db and ns.db.logoMotion) then
		return false
	end
	local played = false
	for _, logo in ipairs(logos) do
		if logo.ready and logo.frame:IsVisible() then
			played = true
			if not logo.spikeGroup:IsPlaying() then
				logo.calmGroup:Stop()
				logo.calm:Hide()
				logo.spike:Show()
				logo.spikeGroup:Play()
			end
		end
	end
	return played
end

-- No item: the log was cleared.
ns.On("SPIKE", function(item)
	if item then
		Logo.PlaySpike()
	end
end)

function Logo.Internals()
	return logos
end
