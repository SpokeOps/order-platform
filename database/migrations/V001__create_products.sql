create table products (
  sku      text primary key,
  name     text not null,
  on_hand  integer not null check (on_hand >= 0)
);
