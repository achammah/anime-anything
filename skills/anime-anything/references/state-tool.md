# Optional continuity check

Use this when off-screen changes, similar objects, ownership, irreversible events or exact placement are risky. Keep the event record outside the film prompt. A simple project can use a short handwritten table. Do not prescribe spreadsheets to a user who asked for a film.

Run the included [checker](../scripts/check_states.py) on the [worked record](../assets/the-tell-states.csv) and [full board](../assets/the-tell.csv) from the skill folder.

```sh
python3 scripts/check_states.py assets/the-tell-states.csv --board assets/the-tell.csv
```

Record facts as UTF-8 CSV with exactly this header. A short illustration for a staged accident follows.

```csv
view,op,item,before,after,why
0,init,ring ropes,,intact,All four ropes anchored
0,init,stair barrier,,intact,Two brackets visible
0,init,blue boxer,,@canvas left,Blue corner
0,init,red boxer,,@canvas right,Red corner
5,change,ring ropes,intact,parted,Shoulder pulls out a fixing
5,change,blue boxer,@canvas left,@upper landing,Recoil carries him through the ropes
5,empty,@canvas left,,,The launch point is unoccupied before pursuit
6,see,stair barrier,intact,,Both brackets remain visible beyond loose ropes
7,change,stair barrier,intact,bent,Back strikes the rail
7,change,blue boxer,@upper landing,@lower landing,Weight carries him down past the rail
8,see,stair barrier,bent,,Buckled rail remains above
8,see,blue boxer,@lower landing,,Green drain beside his planted boot
```

- **view** is a whole-number view ID. Set initial facts at zero. Then list real actions in their exact order including multiple rows within one view. Quote a value containing a comma.
- **item** always uses one stable spelling. Track an attribute separately when it can change independently, for example "door angle" and "door lock".
- **init** establishes a starting value in after. Leave before blank. Use a value such as "absent" for something that appears later.
- **change** requires the expected current value in before and the new value in after. Describe the cause under why. An object carried between positions can have two changes inside one shot.
- **see** tests what should be true while leaving the state untouched. Give the relevant state in before. Leave after blank. In a plan, record the intended visible evidence under why. During inspection, make a distinct copy with what can actually be seen. Preserve the planned changes and replace the observations with independently read facts. If a necessary fact cannot be seen, flag it as unresolved. Never report planned checks as observations.
- **empty** checks a required vacancy at this exact step. Put the exclusive @slot in item, leave both states blank, and give the reason. For instance, `21,empty,@socket,,,The old fuse has cleared before replacement`. Use for routes, escape gaps and the space between removing and replacing an object. List the inventory first. Check spelling against the layout since the script cannot distinguish a never-used location from a typo. Check the picture separately for intrusions and apparent overlaps.
- A value beginning with @ names an exclusive place or slot. Use the same name every time. A gripped piece might go from @c3 to @left fingers and then @table edge. If two people can share a room, use a plain value for the room or distinct exclusive footprints within it. Ordinary values such as intact are repeatable.
- With --board, use real for physical events. Keep hypothetical changes outside the real record. For a memory or dream needing its own continuity, give it a separate record initialized from the appropriate moment.

**Try to break it.** In a working copy of the chess record, change the g-pawn's initial square to @h1. The occupied square should fail. In the accident example, mark the stair barrier bent in view 6 instead of intact. The observation should conflict with the surviving state. An unexpected second break from an intact state should fail too. Correct the earliest wrong action or picture and repeat.

The checker sees only the rows provided. It cannot infer an omitted event, reason about depth, inspect pixels, check the text under why, enforce chess movement rules or decide whether a performance is convincing. A fictional transition could be consistent in this table and physically impossible. Run [domain and picture review](domain-logic.md) independently.
