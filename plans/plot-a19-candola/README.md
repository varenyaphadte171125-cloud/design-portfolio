# Plot A-19, Candola (Ponda, Goa): Stilt + G+1 residence

Revision **v4** (25-12-2026): the v3 stilt + G+1 set updated to the client's hand mark-up (balconies, GF re-planning, FF master suite).

| File | What it is |
|---|---|
| `Plot_A19_House_Plans_TCP_v9_Stilt.pdf` | 5 × A3 sheets: site plan & area statement, stilt plan (new), GF plan, FF plan, front & side elevations |
| `Plot_A19_House_Plans_TCP_v9_Stilt.dxf` | Same sheets in AutoCAD R2010 DXF, model space at true size in **mm**, laid out left to right; layers A-WALL, A-COLS, A-DOOR, A-GLAZ, A-STAIR, A-FURN, A-DIMS, A-TEXT, A-ELEV, A-ROOF, A-SITE, A-FRAME |
| Renders | Front and side elevation renders were made in Higgsfield (in the user's Higgsfield library), in the style of the client's reference image |
| `generate_drawings.py` | Parametric source: `pip install ezdxf reportlab && python3 generate_drawings.py` rebuilds the PDF + DXF |

## What changed in v9 (stair shifted, privacy)
- The **stair** moves to the SW corner, beside the living room, on all three levels: stilt, GF and FF. It is still dog-legged and glazed on the south side, and it climbs clockwise. A stair in the SW is fine in Vastu.
- **GF:** the order along the south, from west to east, is now stair, lobby + common toilet, bedroom, store.
  - The stair opens into the living room.
  - The common toilet is reached through a lobby off the living room.
  - The bedroom is now entered from the dining area, for privacy.
  - At the stair, the front arched opening is fixed glazing; the French doors to the living room stay.
- **FF:** the same order: stair (open to the hall, with an SS railing), Toilet 1, Master BR 1, washroom.
  - Master BR 1 is entered from the hall, and its south balcony moves to x 5.5–8.3.
- **Stilt:** the stair and a new entrance lobby, with its door on the north, are at the SW.
  - The 2 cars are now in tandem in the north bay, and 2-wheelers go in the south bay.
  - The old lobby becomes the office lobby.
- **Area statement:** stilt counted area 29.53 sq.m; total FAR 227.01 sq.m (0.74).
- **Trade-off:** the GF bedroom and Master BR 1 are no longer in the SW, so they are no longer in the Vastu-preferred zone.

## What changed in v8 (windows removed)
- **Dev Ghar:** both windows removed (north and east).
- **Dining area:** north window removed. Light now comes from the balcony door.
- **GF bedroom and GF living room:** the small front windows beside the French doors to the front balcony removed.
- **Master BR 1 and Master BR 2 (suite):** the south windows beside the south balcony doors removed.
- The front and south elevations are updated to match.

## What changed in v7 (GF front balcony per photo)
- **GF front balcony** now runs the full 6.37 m width of the road (west) side, 1.19 m deep, serving both the bedroom and the living room. It is now 7.6 sq.m; before, it was 3.1 sq.m and served the living room only.
- The bedroom and the living room each get a pair of **arched French doors** onto the balcony, plus a small arched window.
- **GF front elevation** redrawn after the reference photo: a cast classical balustrade between stone piers with planters, keystones on the arches, and stone pilasters with wall lamps. The ground floor now matches the first floor.

## What changed in v6 (front balcony per photo)
- **FF front balcony** runs the full 6.37 m width of the west (road) face, 1.19 m deep, serving the family hall and Master BR 1. It has a **bowed centre** projecting 1.50 m, carried on **2 classical columns** (280 dia.) that rise from ground level through the stilt. The columns are shown on the stilt and GF plans.
- **FF front wall:** two pairs of arched French doors with sunburst glazing bars and keystones, and two arched side windows. The MBR 1 box window is replaced.
- **Front elevation** redrawn after the client's reference photo: stone pilasters with wall lamps, an ornamental wrought-iron railing between stone piers with planters, a dentil eaves cornice, and a central pediment with relief medallion and tiled gable.
- New **sheet 6**: front elevation at 1:50. The set now has 6 sheets.
- **To verify:** whether the 1.50 m bow is permitted in the 5.00 m front setback, and the column foundations, with TCP / the structural engineer.

## What changed in v5 (Vastu)
- **Dev Ghar kept in its original NE corner** (Ishanya), with the idol on the east wall. This replaces the v4 move next to the living room. The wash passage is restored, with a basin, and the east balcony now opens off it.
- **GF:** living room 19.3 sq.m (NW), dining 15.2 sq.m (north, next to the kitchen). In the SE kitchen the hob is on the east wall, so the cook faces east; the sink is in the kitchen's NE corner and the fridge in its NW corner.
- **Stilt:** the toilet is moved out of the NE corner into the south, off the lobby. The NE corner is now a pump room with the sump (water in the NE). The home office is now 9.0 sq.m.
- **Roof:** the overhead tank is moved to the SW corner of the roof loft.
- A **Vastu zoning** summary is added on sheet 1: pooja NE, kitchen SE, master bedroom SW, living NW, stair S (climbs clockwise), no toilet in NE, sump and RWH NE, septic NW, OHT SW.
- **Still to check against Vastu:** the FF master suite is in the SE, and there are balconies on the south side. Both follow the client mark-up.

## What changed in v4 (client mark-up)
- **Balconies.** GF: living (north), dining (north), dining (east), kitchen (south, 0.90 m deep), plus the existing front balcony. FF: Master BR 1 (south) and master suite (south), both 0.90 m deep, plus the existing front balcony. All are drawn dashed on the site plan and shown on both elevations.
- **GF.** Dev Ghar moved next to the living room, with no window. A new wall with a door separates living and dining. The stair and lobby are closed off from the living area by a wall along the spine, with doors to the lobby and to the dining. The old Dev Ghar and wash passage are merged into the dining area (23.6 sq.m) with a wash basin. The east back door is removed, because GF is now above the stilt.
- **FF.** Master Bedroom 2 is merged with the sitting area into a 24.2 sq.m **master suite**: wardrobe, dressing area, attached washroom, study table and south balcony. A new wall with a door separates the suite from the hall, which is now 31.1 sq.m. Box windows added to MBR 1 (west) and the suite (east).
- **Stair.** The south wall is fully glazed on GF and FF, so the steps are visible from outside.
- **Not done yet:** the "interchange" note under the GF common toilet / stair. Swapping the stair and toilet would move the stair over the stilt's second car bay, so this needs confirming first.

## What changed in v3 (from v2)
- **New stilt floor** (+0.15, 3.00 m floor to floor, 2.55 m clear below beams): open parking for 2 cars (2.5 × 5.0) plus 2-wheelers, an entrance lobby, the dog-legged stair continued down, a 12 sq.m home office, a toilet and a utility/pump room. The RCC grid uses 300 × 450 columns.
- The building is now 3.00 m higher: GF +3.15, FF +6.25, eaves +9.35, ridge +11.15 (10.25 m to mid-roof).
- The main entry moves to the stilt lobby. The old GF west door now opens onto a new front balcony (1.19 × 2.60) that matches the FF balcony.
- Roof changed from a flat terrace to a **hipped Mangalore-tile roof**. The OHT sits in the roof loft over the stair and the solar heater on the south slope.
- Area statement updated: FAR area 221.69 sq.m (0.72); coverage unchanged at 32.2 %. Car parking moved from the front setback to the stilt; car gate widened to 5.0 m.

> Stilt exemptions, FAR and height figures are assumed and must be checked against the ODP and GLDBCR-2010 with Goa TCP / Panchayat.
