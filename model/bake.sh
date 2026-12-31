set -e
c++ -std=c++17 -O3 bake.cpp -o bake
c++ -std=c++17 -O3 climate.cpp -o climate
./bake
./climate
gzip -3 -c climate.bin > climate.gz
gzip -3 -c light.bin > light.gz
