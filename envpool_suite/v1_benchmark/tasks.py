TASKS=['Assembly','Disassemble','Basketball','BinPicking','BoxClose','PegInsertSide','StickPush','StickPull','PickPlaceWall','ShelfPlace']
DEV=[417,821,1223]
TEST=[483917,771119,386587,960173,624209,255973,310573,792217,856061,101239,521047,918281]
# Declared before touching any held-out results: 12 dev starts, 50 paired held-out starts.
from random import Random
DEV += Random(8045).sample(range(10000,20000),9)
TEST += Random(521783).sample(range(1000000,2000000),38)
assert len(set(DEV+TEST))==62
