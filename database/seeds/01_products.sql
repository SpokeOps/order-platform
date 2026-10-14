insert into products (sku, name, on_hand) values
  ('HB-1042', 'Hex bolt M8 x 40, box of 100', 1840),
  ('HB-2210', 'LED panel light, 40 W', 265),
  ('HB-3307', 'Cut-resistant gloves, pair', 912),
  ('HB-4115', 'Conduit clamp, 20 mm', 3300)
on conflict (sku) do nothing;
