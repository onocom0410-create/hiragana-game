"""Overture Maps layers for the Fujisawa-Enoshima area -> $ENO_DATA/*.parquet (ODbL, see enoshima/credits.txt)"""
import os,pyarrow.dataset as ds,pyarrow.fs as fs,pyarrow.compute as pc,pyarrow.parquet as pq
D=os.environ['ENO_DATA'];REL='2026-12-16.0';x0,y0,x1,y1=139.43,35.285,139.54,35.385
s3=fs.S3FileSystem(anonymous=True,region='us-west-2')  # behind a proxy: add proxy_options / tls_ca_file_path
f=(pc.field('bbox','xmin')<x1)&(pc.field('bbox','xmax')>x0)&(pc.field('bbox','ymin')<y1)&(pc.field('bbox','ymax')>y0)
for theme,typ in (('buildings','building'),('transportation','segment'),('base','water'),('base','land'),('base','land_use'),('base','land_cover')):
    t=ds.dataset(f'overturemaps-us-west-2/release/{REL}/theme={theme}/type={typ}/',filesystem=s3,format='parquet').to_table(filter=f)
    pq.write_table(t,f'{D}/{typ}.parquet');print(typ,t.num_rows)
