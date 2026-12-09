-- New packages, add-ons and travel fees for the rebuilt /weddings/, /events/ and /portraits/ booking.
-- Applied to live Supabase together with spodja-create-enquiry v9 (enforces metadata.only / metadata.not_with).
-- Additive: the old wedding offers stay as they are until switched off at the end.

-- "Photos only" is a discount (a negative add-on). Totals are clamped at R0 in spodja-create-enquiry.
alter table spodja_addons drop constraint if exists spodja_addons_price_cents_check;
alter table spodja_addons add constraint spodja_addons_price_cents_check check (price_cents >= -500000);

insert into spodja_offers (offer_key, service_type, name, price_cents, deposit_percent, metadata) values
  ('wedding-vow-2027',         'weddings', 'The Vow',         745000, 25, '{"hours":6,"photos":"300+","includes":["ceremony film","highlight reel","keepsake usb"]}'),
  ('wedding-celebration-2027', 'weddings', 'The Celebration', 1195000, 25, '{"hours":10,"photos":"500+","includes":["ceremony film","highlight reel","drone","free travel gauteng + north west","keepsake usb"]}'),
  ('wedding-legacy-2027',      'weddings', 'The Legacy',      1895000, 25, '{"hours":"4+10","photos":"800+","includes":["ceremony films","highlight reels","drone","pre-wedding shoot or R1,500 print credit","premium book","free travel gauteng + north west","keepsake usb"]}'),
  ('wedding-custom-2027',      'weddings', 'Build your own',  495000, 25, '{"hours":4,"photos":"200+","includes":["ceremony film","highlight reel","keepsake usb"]}')
on conflict (offer_key) do update set name = excluded.name, price_cents = excluded.price_cents,
  deposit_percent = excluded.deposit_percent, metadata = excluded.metadata, active = true, updated_at = now();

insert into spodja_addons (addon_key, service_type, name, price_cents, metadata) values
  ('wedding-photos-only',          'weddings', 'Photos only (no video)', -150000, '{"only":["wedding-custom-2027"]}'),
  ('wedding-extra-hour-1',         'weddings', 'Extra hour',             150000, '{}'),
  ('wedding-extra-hour-2',         'weddings', 'Extra hour',             150000, '{}'),
  ('wedding-extra-hour-3',         'weddings', 'Extra hour',             150000, '{}'),
  ('wedding-extra-hour-4',         'weddings', 'Extra hour',             150000, '{}'),
  ('wedding-lobola-negotiations',  'weddings', 'Lobola negotiations', 150000, '{"only":["wedding-custom-2027","wedding-vow-2027","wedding-legacy-2027"]}'),
  ('wedding-drone',                'weddings', 'Drone',                  230000, '{"not_with":["wedding-celebration-2027","wedding-legacy-2027"]}'),
  ('wedding-prewedding-shoot',     'weddings', 'Pre-wedding shoot',      150000, '{"not_with":["wedding-legacy-2027"]}'),
  ('wedding-second-photographer',  'weddings', 'Second photographer',    250000, '{}'),
  ('wedding-highlight-film',       'weddings', 'Highlight film, 3 to 5 minutes', 250000, '{}'),
  ('wedding-premium-book',         'weddings', 'Premium photo book',     239900, '{"not_with":["wedding-legacy-2027"]}'),
  ('wedding-travel-500',           'weddings', 'Travel',                 50000, '{"not_with":["wedding-celebration-2027","wedding-legacy-2027"]}'),
  ('wedding-travel-1000',          'weddings', 'Travel',                 100000, '{"not_with":["wedding-celebration-2027","wedding-legacy-2027"]}'),
  ('wedding-travel-1500',          'weddings', 'Travel, closer to Mahikeng', 150000, '{"not_with":["wedding-celebration-2027","wedding-legacy-2027"]}')
on conflict (addon_key) do update set name = excluded.name, price_cents = excluded.price_cents,
  metadata = excluded.metadata, active = true, updated_at = now();

-- spodja-create-enquiry refuses an add-on whose metadata.only leaves out the chosen offer, or whose
-- metadata.not_with names it (things already included, free travel), and never lets a total go below zero.
-- Then switch the old wedding offers off:
-- update spodja_offers set active = false where service_type = 'weddings' and offer_key not like '%-2027';

-- Events: the three packages finally get offer keys, so events can be paid online.
insert into spodja_offers (offer_key, service_type, name, price_cents, deposit_percent, metadata) values
  ('event-lite-2027',     'events', 'The Lite Story',   180000, 50, '{"hours":1,"photos":30,"reel_seconds":15}'),
  ('event-showtell-2027', 'events', 'The Show & Tell',  350000, 50, '{"hours":2,"photos":60,"reel_seconds":45}'),
  ('event-stopper-2027',  'events', 'The Show Stopper', 650000, 50, '{"hours":4,"photos":120,"reel_seconds":60,"includes":["drone"]}')
on conflict (offer_key) do update set name = excluded.name, price_cents = excluded.price_cents,
  deposit_percent = excluded.deposit_percent, metadata = excluded.metadata, active = true, updated_at = now();

insert into spodja_addons (addon_key, service_type, name, price_cents, metadata) values
  ('event-extra-hour-1', 'events', 'Extra hour', 120000, '{}'),
  ('event-extra-hour-2', 'events', 'Extra hour', 120000, '{}'),
  ('event-extra-hour-3', 'events', 'Extra hour', 120000, '{}'),
  ('event-extra-hour-4', 'events', 'Extra hour', 120000, '{}'),
  ('event-drone', 'events', 'Drone', 230000, '{"not_with":["event-stopper-2027"]}'),
  ('event-second-photographer', 'events', 'Second photographer', 250000, '{}'),
  ('event-premium-book', 'events', 'Premium photo book', 239900, '{}'),
  ('event-travel-500', 'events', 'Travel', 50000, '{}'),
  ('event-travel-1000', 'events', 'Travel', 100000, '{}'),
  ('event-travel-1500', 'events', 'Travel, closer to Mahikeng', 150000, '{}'),
  -- Portraits keep their existing offers (portrait-bronze/silver/gold) and reel add-on; only travel is new.
  ('portrait-travel-500', 'portraits', 'Travel', 50000, '{}'),
  ('portrait-travel-1000', 'portraits', 'Travel', 100000, '{}'),
  ('portrait-travel-1500', 'portraits', 'Travel, closer to Mahikeng', 150000, '{}')
on conflict (addon_key) do update set name = excluded.name, price_cents = excluded.price_cents,
  metadata = excluded.metadata, active = true, updated_at = now();
-- Later: switch the old event offers off.
-- update spodja_offers set active = false where service_type = 'events' and offer_key not like '%-2027';

-- Portrait reel is already included in Silver and Gold.
update spodja_addons set metadata = metadata || '{"not_with":["portrait-silver","portrait-gold"]}', updated_at = now()
where addon_key = 'portrait-short-reel';
