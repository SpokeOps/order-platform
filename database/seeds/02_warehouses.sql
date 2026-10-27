insert into warehouses (code, city, state) values
  ('KC1', 'Kansas City', 'MO'),
  ('KC2', 'Lenexa', 'KS'),
  ('OMA', 'Omaha', 'NE'),
  ('DSM', 'Des Moines', 'IA'),
  ('ICT', 'Wichita', 'KS'),
  ('TUL', 'Tulsa', 'OK'),
  ('STL', 'St. Louis', 'MO'),
  ('SGF', 'Springfield', 'MO'),
  ('LNK', 'Lincoln', 'NE'),
  ('TOP', 'Topeka', 'KS'),
  ('COU', 'Columbia', 'MO')
on conflict (code) do nothing;
