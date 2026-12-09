-- New wedding packages, add-ons and travel fees for the rebuilt /weddings/ page.
-- NOT APPLIED. Run only when the new page goes live, in the same release.
-- Additive: the old wedding offers stay as they are until switched off at the end.

insert into spodja_offers (offer_key, service_type, name, price_cents, deposit_percent, metadata) values
  ('wedding-vow-2027',         'weddings', 'The Vow',         745000, 25, '{"hours":6,"photos":"300+","includes":["ceremony film","highlight reel","keepsake usb"]}'),
  ('wedding-celebration-2027', 'weddings', 'The Celebration', 1195000, 25, '{"hours":10,"photos":"500+","includes":["ceremony film","highlight reel","drone","free travel gauteng + north west","keepsake usb"]}'),
  ('wedding-legacy-2027',      'weddings', 'The Legacy',      1895000, 25, '{"hours":"4+10","photos":"800+","includes":["ceremony films","highlight reels","drone","pre-wedding shoot or R1,500 print credit","premium book","free travel gauteng + north west","keepsake usb"]}'),
  ('wedding-custom-2027',      'weddings', 'Build your own',  495000, 25, '{"hours":4,"photos":"200+","includes":["ceremony film","highlight reel","keepsake usb"]}')
on conflict (offer_key) do update set name = excluded.name, price_cents = excluded.price_cents,
  deposit_percent = excluded.deposit_percent, metadata = excluded.metadata, active = true, updated_at = now();

insert into spodja_addons (addon_key, service_type, name, price_cents, metadata) values
  ('wedding-photos-only',          'weddings', 'Photos only (no video)', -150000, '{"only":"wedding-custom-2027"}'),
  ('wedding-extra-hour-1',         'weddings', 'Extra hour',             150000, '{}'),
  ('wedding-extra-hour-2',         'weddings', 'Extra hour',             150000, '{}'),
  ('wedding-extra-hour-3',         'weddings', 'Extra hour',             150000, '{}'),
  ('wedding-extra-hour-4',         'weddings', 'Extra hour',             150000, '{}'),
  ('wedding-lobola-negotiations',  'weddings', 'Lobola negotiations (early-morning arrival)', 150000, '{"only":["wedding-custom-2027","wedding-vow-2027","wedding-legacy-2027"],"arrival":"05:30"}'),
  ('wedding-drone',                'weddings', 'Drone',                  230000, '{}'),
  ('wedding-prewedding-shoot',     'weddings', 'Pre-wedding shoot',      150000, '{}'),
  ('wedding-second-photographer',  'weddings', 'Second photographer',    250000, '{}'),
  ('wedding-highlight-film',       'weddings', 'Highlight film, 3 to 5 minutes', 250000, '{}'),
  ('wedding-premium-book',         'weddings', 'Premium photo book',     239900, '{}'),
  ('wedding-travel-500',           'weddings', 'Travel',                 50000, '{"free_with":["wedding-celebration-2027","wedding-legacy-2027"]}'),
  ('wedding-travel-1000',          'weddings', 'Travel',                 100000, '{"free_with":["wedding-celebration-2027","wedding-legacy-2027"]}'),
  ('wedding-travel-1500',          'weddings', 'Travel, closer to Mahikeng', 150000, '{"free_with":["wedding-celebration-2027","wedding-legacy-2027"]}')
on conflict (addon_key) do update set name = excluded.name, price_cents = excluded.price_cents,
  metadata = excluded.metadata, active = true, updated_at = now();

-- Before go-live, check in spodja-create-enquiry that:
--   1. a negative add-on (photos only) is accepted and the total never drops below zero;
--   2. add-ons included in a package (drone on Celebration/Legacy, book/pre-wedding on Legacy)
--      and travel on Celebration/Legacy are refused server-side, not only hidden by the page.
-- Then switch the old wedding offers off:
-- update spodja_offers set active = false where service_type = 'weddings' and offer_key not like '%-2027';
