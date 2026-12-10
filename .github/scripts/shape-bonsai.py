"""Give the pinned git-bonsai renderer an asymmetric twin-trunk juniper shape."""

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
        style: 'sokan',
        species: 'juniper',
        palettes: ['Jade', 'Teal', 'Spruce'],
        baseRadius: 10,
        lean: 0,
        rootFlare: 4,
        foliage: 0.84,
        flowers: 0,
        deadRatio: 0,
        shari: true,
        uro: false,
        rock: false,
        trunks: [{ dx: 0, scale: 1, lean: -0.2 }, { dx: 4, scale: 0.62, lean: 0.25 }],
    });
""",
))

skeleton = renderer / "skeleton.js"
source = skeleton.read_text()
start = source.index("    dna.trunks.forEach(")
end = source.index("    // normalize births", start)
skeleton.write_text(source[:start] + """    // Grow two unequal trunks from a shared base, with staggered branch pads.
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
    const forkPoint = [baseX + 1, 187];
    const root = addSegment([baseX, baseY], forkPoint, -1, 0);
    const taller = [
        forkPoint, [104, 174], [91, 155], [88, 137], [100, 117],
        [104, 100], [97, 84], [87, 68], [85, 56],
    ];
    const shorter = [
        forkPoint, [135, 176], [154, 162], [166, 146],
        [166, 132], [157, 120], [162, 109],
    ];
    const tallerTiers = [
        { at: 3, elbow: [62, 141], tips: [[45, 134], [65, 129], [82, 128]] },
        { at: 4, elbow: [126, 110], tips: [[121, 100], [140, 101]] },
        { at: 6, elbow: [65, 86], tips: [[48, 81], [67, 75], [86, 76]] },
        { at: 8, elbow: [94, 55], tips: [[72, 50], [91, 46], [111, 53]] },
    ];
    const shorterTiers = [
        { at: 3, elbow: [191, 147], tips: [[184, 138], [203, 139], [221, 145]] },
        { at: 5, elbow: [137, 128], tips: [[116, 122], [137, 119]] },
        { at: 6, elbow: [174, 109], tips: [[155, 100], [179, 101], [197, 108]] },
    ];
    const trainTrunk = (points, tiers) => {
        let parent = root;
        points.slice(1).forEach((point, i) => {
            parent = addSegment(points[i], point, parent, 0);
            const tier = tiers.find(({ at }) => at === i + 1);
            if (tier) trainBranch(point, tier, parent);
        });
    };
    const trainBranch = (point, tier, parent) => {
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
    };
    trainTrunk(taller, tallerTiers);
    trainTrunk(shorter, shorterTiers);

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
    Jade: ['#163d33', '#25624d', '#428e67', '#7dc397'],
    Teal: ['#153a48', '#206779', '#39949d', '#77c5bf'],
    Spruce: ['#1b3e45', '#2b626a', '#448b86', '#7fb8a2'],
});
''',
)
old_pot = "9: '#4f2a1d', 10: '#77402a', 11: '#a05c3b'"
if source.count(old_pot) != 1:
    raise SystemExit("Could not locate the pinned renderer's pot colors")
palette.write_text(source.replace(
    old_pot, "9: '#292c35', 10: '#424955', 11: '#687685'"
))
