#pragma once

#include <string>
#include <string_view>

// A small table for the tests: plain shapes, every kind of element, and
// rules that use them.
namespace pinball_test {

inline constexpr std::string_view kPackTable = R"json({
"format": 1, "id": "test", "title": "Test Table",
"width": 600, "height": 1400, "ballDiameter": 30, "balls": 2,
"plunger": {"ball": [570, 1300], "travel": 50, "maxSpeed": 1800},
"art": {"background": "bg.png", "ball": "ball.png"},
"elements": [
 {"type": "wall", "closed": true, "points": [[10,10],[590,10],[590,1390],[10,1390]]},
 {"type": "wall", "points": [[540,500],[540,1390]]},
 {"type": "wall", "points": [[540,1330],[590,1330]]},
 {"type": "flipper", "id": "left", "button": "left", "pivot": [180,1250], "length": 100,
  "baseRadius": 14, "tipRadius": 8, "restDeg": 30, "activeDeg": -30},
 {"type": "flipper", "id": "right", "button": "right", "pivot": [380,1250], "length": 100,
  "baseRadius": 14, "tipRadius": 8, "restDeg": 150, "activeDeg": 210},
 {"type": "bumper", "id": "bumper", "center": [300,400], "radius": 40},
 {"type": "kicker", "id": "sling", "points": [[60,1000],[120,1100]]},
 {"type": "drop", "id": "bank_a", "points": [[100,600],[140,600]]},
 {"type": "drop", "id": "bank_b", "points": [[150,600],[190,600]]},
 {"type": "sensor", "id": "lane", "center": [80,200], "radius": 30},
 {"type": "hole", "id": "saucer", "center": [450,200], "radius": 30, "hold": 0.5,
  "exit": [450,260], "exitVelocity": [0,300]},
 {"type": "post", "id": "mover", "center": [300,800], "radius": 20,
  "motion": {"type": "slide", "offset": [100,0], "period": 4}},
 {"type": "drain", "center": [280,1370], "size": [520,40]}
],
"sprites": [
 {"id": "wheel", "image": "wheel.png", "columns": 4, "x": 100, "y": 100, "w": 80, "h": 80,
  "motion": {"type": "spin", "pivot": [140,140], "speed": 90}},
 {"id": "flash", "image": "flash.png", "columns": 2, "fps": 10, "loop": false, "hidden": true,
  "x": 260, "y": 360, "w": 80, "h": 80}
],
"lamps": [
 {"id": "word_a", "image": "a.png", "x": 0, "y": 0, "w": 20, "h": 20},
 {"id": "word_b", "image": "b.png", "x": 30, "y": 0, "w": 20, "h": 20}
],
"sounds": [{"name": "bumper", "file": "bumper.wav"}, {"name": "main", "file": "main.wav", "music": true}],
"rules": [
 {"on": "start", "do": [{"music": "main"}]},
 {"on": "hit:bumper", "do": [{"score": 100}, {"play": "flash"}]},
 {"on": "enter:lane", "do": [{"lamp": "word_a"}]},
 {"on": "enter:saucer", "do": [{"lamp": "word_b"}, {"score": 500}]},
 {"on": "lit:word_", "do": [{"multiball": 3}, {"message": "MULTIBALL"}]},
 {"on": "down:bank_", "do": [{"score": 1000}, {"resetDrops": "bank_"}, {"multiplier": 1}]}
]
})json";

}  // namespace pinball_test
