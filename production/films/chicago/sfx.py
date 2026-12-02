"""Chicago sound: street (horses, mud, carriages), council gavel, cellar jacks + whistle, dining-room china, the guy."""
import os, sys
FILMDIR = os.path.dirname(os.path.abspath(__file__)); COMMON = os.path.join(FILMDIR, '..', 'common')
exec(open(os.path.join(FILMDIR, 'story.py')).read()); exec(open(os.path.join(COMMON, 'core_sfx.py')).read())
# hook: groaning timber + jacks, crowd gasp, whoosh into the dining room
bed('rumble_quake', 0.0, B('hook'), -12); put('wood_creak', 0.15, -6); put('ratchet_wrench', 0.5, -9); put('wood_creak', 1.1, -8, rate=0.8)
put('crowd_gasp', 0.9, -12); put('pro_whoosh_big_windy', 1.55, -9)
bed('cutlery_plate', A('hookin'), B('hookin'), -16); put('spoon_stir', 2.0, -14); put('glass_cheers', 2.9, -15); put('wood_creak', 2.3, -12, rate=0.7)
# swamp + mud: wind, horses, squelch, a man stuck
bed('wind_trees', A('swamp'), B('swamp'), -14); put('wings_flap', 3.9, -18); put('whoosh_fast_heavy', A('swamp') - 0.15, -14)
bed('horse_trot', A('mud'), B('sick'), -17); put('horse_neigh', 6.3, -10); put('step_mud', 6.9, -9); put('step_mud', 7.4, -10); put('puddle_1', 7.8, -12)
put('whip_crack' if os.path.exists(os.path.join(SFXDIR, 'whip_crack.wav')) else 'hit_wood', 7.2, -12)
put('cough_person', CUE['sick'] - 0.5, -8); put('cough_person', CUE['sick'] + 0.4, -11); bed('fly_buzz' if os.path.exists(os.path.join(SFXDIR, 'fly_buzz.wav')) else 'night_crickets', A('sick'), B('sick'), -20)
# council: murmur + the gavel on 'raise'
bed('laugh_crowd', A('decision'), CUE['raise_'] - 0.2, -24); put('gavel_strike', CUE['raise_'], -4); put('gavel_strike', CUE['raise_'] + 0.25, -8); put('crowd_gasp', CUE['raise_'] + 0.3, -11)
# cellar: drips, creaks, lanterns; whistle; every jack ratchets together
bed('rumble_quake', A('workers'), B('turn'), -20); put('water_drop', 14.4, -16); put('water_drop', 15.9, -18); put('wood_creak', 16.4, -13)
put('whistle_referee', CUE['whistle'], -3)
for k in range(5): put('ratchet_wrench', CUE['turn'] + k * 0.42, -8 - (k % 2) * 2, dur=0.6)
put('wood_creak', CUE['tiny'], -9, rate=0.75)
# up: the crowd in the street gasps then cheers, timber groans
bed('wood_creak', A('up'), B('up'), -12); put('crowd_gasp', A('up') + 0.2, -10); put('crowd_cheer', CUE['up'], -9); put('horse_neigh', 22.3, -16)
# dinner + window: china, a spoon, a chandelier tinkle, the window
bed('cutlery_plate', A('dinner'), B('window'), -18); put('spoon_stir', 24.2, -13); put('plate_set', CUE['tea'] - 0.1, -12); put('glass_cheers', 25.4, -16)
put('window_open', CUE['look'] - 0.3, -12, dur=1.6, fo=0.4); put('wood_creak', 29.3, -10)
# joke: front door, he steps out onto... a ladder
put('door_opening', A('joke') + 0.05, -10); put('bell_desk', A('joke') + 0.1, -13); put('step_floorboard', A('joke') + 0.45, -11); put('step_floorboard', A('joke') + 0.8, -12)
put('wood_creak', A('joke') + 1.05, -9); put('gasp_breath', A('joke') + 1.1, -9); put('crowd_gasp', A('joke') + 1.3, -15)
bed('cutlery_plate', A('end'), DUR, -20)
for t in (A('hookin'), A('swamp'), A('mud'), A('decision'), A('workers'), A('up'), A('dinner'), A('window'), A('joke'), A('end')): put('whoosh_fast_heavy', t - 0.15, -16)
finish(os.path.join(FILMDIR, 'vo.wav'), os.path.join(FILMDIR, 'mix.wav'))
