create table stock (
  sku        text not null references products (sku),
  warehouse  text not null references warehouses (code),
  on_hand    integer not null check (on_hand >= 0),
  primary key (sku, warehouse)
);
