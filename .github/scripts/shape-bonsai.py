"""Give the pinned git-bonsai renderer an informal upright juniper shape."""

from pathlib import Path
import sys


def insert_before(source, marker, addition):
    if source.count(marker) != 1:
        raise SystemExit(f"Pinned git-bonsai renderer is missing {marker.strip()}")
    return source.replace(marker, addition + marker)


renderer = Path(sys.argv[1]) / "dist" / "src"

dna = renderer / "index.js"
dna.write_text(insert_before(
    dna.read_text(),
    "    const skel = ",
    """    Object.assign(dna, {
        style: 'slanted',
        species: 'juniper',
        palettes: ['Copper', 'Amber', 'Persimmon'],
        baseRadius: 16,
        rootFlare: 4,
        foliage: 0.84,
        flowers: 0,
        deadRatio: 0,
        shari: true,
        uro: true,
        rock: false,
        trunks: [{ dx: 0, scale: 1, lean: 0 }],
    });
""",
))

skeleton = renderer / "skeleton.js"
source = skeleton.read_text()
start = source.index("    dna.trunks.forEach(")
end = source.index("    // normalize births", start)
skeleton.write_text(source[:start] + """    // Train one curved trunk, then give each foliage tier its own branch.
    bases.push({ x: baseX, y: baseY, r: dna.baseRadius });
    const addSegment = (from, to, parent, order) => {
        const [ax, ay] = from;
        const [bx, by] = to;
        segs.push({
            ax, ay, bx, by, parent, order, birth: clock++,
            twig: false, dead: false, epoch: 0, radius: 1,
        });
        return segs.length - 1;
    };
    const trunk = [
        [baseX, baseY], [baseX - 15, 187], [baseX - 20, 171],
        [baseX - 17, 154], [baseX - 4, 140], [baseX + 10, 127],
        [baseX + 15, 112], [baseX + 10, 98], [baseX - 4, 84],
        [baseX - 10, 68], [baseX - 4, 58],
    ];
    const tiers = [
        { at: 3, elbow: [69, 145], tips: [[37, 141], [59, 139], [82, 138]] },
        { at: 5, elbow: [164, 137], tips: [[176, 128], [199, 132], [220, 137]] },
        { at: 6, elbow: [86, 111], tips: [[56, 108], [79, 102], [100, 101]] },
        { at: 8, elbow: [154, 97], tips: [[159, 89], [179, 94], [199, 101]] },
        { at: 9, elbow: [87, 74], tips: [[72, 71], [94, 65]] },
        { at: 10, elbow: [122, 63], tips: [[102, 56], [124, 53], [145, 62]] },
    ];
    let parent = -1;
    trunk.slice(1).forEach((point, i) => {
        parent = addSegment(trunk[i], point, parent, 0);
        const tier = tiers.find(({ at }) => at === i + 1);
        if (!tier) return;
        const [elbowX, elbowY] = tier.elbow;
        const [trunkX, trunkY] = point;
        const shoulder = [trunkX * 0.68 + elbowX * 0.32, trunkY * 0.68 + elbowY * 0.32 + 8];
        const branch = addSegment(point, shoulder, parent, 1);
        const fork = addSegment(shoulder, tier.elbow, branch, 1);
        for (const [x, y] of tier.tips) {
            const twig = [elbowX * 0.4 + x * 0.6, elbowY * 0.4 + y * 0.6 + 4];
            const twigBase = addSegment(tier.elbow, twig, fork, 2);
            const segIdx = addSegment(twig, [x, y], twigBase, 3);
            padSites.push({ x, y, segIdx, order: 3 });
        }
    });

""" + source[end:])

foliage = renderer / "foliage.js"
source = foliage.read_text()
old_radius = "3.2 + dna.foliage * 1.5"
if source.count(old_radius) != 1:
    raise SystemExit("Could not locate the pinned renderer's foliage radius")
foliage.write_text(source.replace(old_radius, "4.3 + dna.foliage * 1.5"))

thickness = renderer / "thickness.js"
thickness.write_text(insert_before(
    thickness.read_text(),
    "    }\n}\n",
    "        if (!s.twig && s.order > 0) s.radius = Math.max(0.5, s.radius * 0.28);\n",
))

palette = renderer / "palette.js"
source = insert_before(
    palette.read_text(),
    "function rampFor(",
    '''Object.assign(exports.LANG_RAMPS, {
    Copper: ['#4f231f', '#8b3b2b', '#c06436', '#ed9c58'],
    Amber: ['#503022', '#965b2e', '#d3903d', '#ffcb72'],
    Persimmon: ['#4f2029', '#963b42', '#d5634c', '#ffa06a'],
});
''',
)
old_pot = "9: '#4f2a1d', 10: '#77402a', 11: '#a05c3b'"
if source.count(old_pot) != 1:
    raise SystemExit("Could not locate the pinned renderer's pot colors")
palette.write_text(source.replace(
    old_pot, "9: '#272137', 10: '#443657', 11: '#68557d'"
))
