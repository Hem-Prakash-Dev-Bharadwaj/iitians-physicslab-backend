"""Theory & 10 Board-Exam Viva-Voce Questions & Answers for all 16 GSEB Practicals."""

from __future__ import annotations
from typing import Dict, List, Tuple

# Each entry: practical_number -> {"theory": str, "viva": List[Tuple[question, answer]]}
PRACTICAL_VIVA_AND_THEORY: Dict[int, Dict[str, object]] = {
    1: {
        "theory": (
            "According to Ohm's Law, at constant temperature and physical conditions, the current (I) "
            "flowing through a metallic conductor is directly proportional to the potential difference (V) "
            "across its ends: V = I * R. The graph of I versus V is a straight line passing through the origin, "
            "and resistance R = 1 / Slope = dV / dI."
        ),
        "viva": [
            ("State Ohm's Law.", "At constant temperature, current I through a conductor is directly proportional to potential difference V (V = I * R)."),
            ("What is the SI unit of electrical resistance?", "Ohm (symbol: Omega)."),
            ("How is an Ammeter connected in a circuit and why?", "In series, because it has very low resistance and must measure total current."),
            ("How is a Voltmeter connected and why?", "In parallel across the resistor, because it has very high resistance."),
            ("What happens if an Ammeter is connected in parallel?", "It causes a short circuit due to its very low resistance, which can damage the meter."),
            ("What is the function of a Rheostat?", "It acts as a variable resistor to control current and vary potential difference."),
            ("Why should the plug key be removed when not taking readings?", "To prevent heating of the wire, which would increase its resistance."),
            ("What does the slope of an I-V graph represent?", "Slope (dI/dV) = 1/R (conductance); therefore R = 1 / Slope."),
            ("On what factors does resistance of a wire depend?", "Length, cross-sectional area, nature of material, and temperature."),
            ("What is specific resistance (resistivity)?", "Resistance of a conductor of unit length and unit cross-sectional area (SI unit: Ohm-m)."),
        ],
    },
    2: {
        "theory": (
            "A Meter Bridge works on the principle of a balanced Wheatstone Bridge. When the galvanometer shows "
            "zero deflection at balancing length l cm, R / X = l / (100 - l), so X = R * (100 - l) / l. "
            "When two resistances R1 and R2 are connected in series, equivalent resistance Rs = R1 + R2."
        ),
        "viva": [
            ("On what principle does a Meter Bridge work?", "Balanced Wheatstone Bridge principle."),
            ("Why is the wire made of Constantan or Manganin?", "They have high resistivity and a very low temperature coefficient of resistance."),
            ("What is a null point?", "The position of the jockey on the wire where the galvanometer shows zero deflection."),
            ("Why should the null point lie between 30 cm and 70 cm?", "To minimize percentage error due to end resistances and scale reading."),
            ("Why are thick copper strips used on the Meter Bridge?", "Copper has negligible resistance, reducing end-resistance errors."),
            ("What is the formula for resistances in series?", "Rs = R1 + R2."),
            ("In series combination, which quantity remains same in both resistors?", "Electric current (I) remains the same."),
            ("Why should the jockey not be pressed hard while sliding?", "Pressing hard scrapes the wire, making its cross-section non-uniform."),
            ("What is the length of a standard Meter Bridge wire?", "100 cm (1 metre)."),
            ("How does resistance change in series combination?", "Total resistance increases and is greater than the largest individual resistance."),
        ],
    },
    3: {
        "theory": (
            "Using the balanced Wheatstone Bridge condition X = R * (100 - l) / l, individual resistances R1, R2 "
            "and their parallel combination Rp are measured. For parallel combination, 1/Rp = 1/R1 + 1/R2, "
            "or Rp = (R1 * R2) / (R1 + R2)."
        ),
        "viva": [
            ("What is the formula for parallel combination of two resistors?", "1/Rp = 1/R1 + 1/R2, i.e., Rp = (R1*R2)/(R1+R2)."),
            ("In parallel combination, which quantity remains same across both resistors?", "Potential difference (V) remains the same."),
            ("Is equivalent parallel resistance smaller or larger than individual resistances?", "Smaller than the smallest individual resistance."),
            ("On what principle does a Meter Bridge work?", "Balanced Wheatstone Bridge."),
            ("Why is Manganin/Constantan used for the bridge wire?", "High resistivity and low temperature coefficient of resistance."),
            ("What is the use of a Resistance Box in the left gap?", "To introduce a known standard resistance R in the bridge."),
            ("What does zero deflection in the galvanometer indicate?", "No current flows through the galvanometer; the bridge is balanced."),
            ("Why do we prefer null point near 50 cm?", "Percentage error in measuring l and (100 - l) is minimum near 50 cm."),
            ("What happens to current when resistors are connected in parallel?", "Total current divides inversely in proportion to each branch resistance."),
            ("What is end error in a Meter Bridge?", "Small extra resistance at the soldered ends where the wire meets copper strips."),
        ],
    },
    4: {
        "theory": (
            "In the half-deflection method, with shunt key K2 open, deflection theta = E / ((R + G) * k). "
            "When K2 is closed and shunt S gives deflection theta/2, galvanometer resistance G = R * S / (R - S). "
            "Figure of merit k = E / ((R + G) * theta) in A/div."
        ),
        "viva": [
            ("What is a Galvanometer?", "A sensitive instrument used to detect small electric currents and their direction."),
            ("What is the formula for Galvanometer resistance by half-deflection method?", "G = (R * S) / (R - S)."),
            ("Define Figure of Merit (k) of a galvanometer.", "Current required to produce a unit deflection (1 division) on its scale."),
            ("What is the SI unit of Figure of Merit?", "Ampere per division (A/div)."),
            ("Why is a high resistance R connected in series with the galvanometer?", "To protect the galvanometer from excess current and keep deflection within scale."),
            ("Why is this called the half-deflection method?", "Because shunt S is adjusted until the deflection drops to half (theta/2)."),
            ("What is the approximate value of G when R >> S?", "G is approximately equal to S."),
            ("What type of galvanometer is used in school labs?", "Moving-coil (Weston type) galvanometer."),
            ("Why should K1 be closed before K2?", "To first obtain full/even deflection theta without shunting."),
            ("How is current sensitivity related to figure of merit?", "Current sensitivity is the reciprocal of figure of merit (1/k)."),
        ],
    },
    5: {
        "theory": (
            "A galvanometer of resistance G and full-scale current Ig is converted into an ammeter of range I "
            "by connecting a low resistance Shunt S in parallel: S = (Ig * G) / (I - Ig)."
        ),
        "viva": [
            ("How is a galvanometer converted into an ammeter?", "By connecting a low resistance (shunt) in parallel with it."),
            ("What is the formula for Shunt resistance S?", "S = (Ig * G) / (I - Ig)."),
            ("What is Ig?", "The current required for full-scale deflection of the galvanometer."),
            ("Why must an ammeter have very low resistance?", "So it does not alter the total current in the circuit when placed in series."),
            ("What is the resistance of an ideal ammeter?", "Zero."),
            ("What happens if we increase the range of an ammeter?", "A smaller shunt resistance S is required."),
            ("Why is shunt wire usually made of thick copper or manganin?", "To provide very low resistance and carry larger current safely."),
            ("How do you verify the converted ammeter?", "By connecting it in series with a standard ammeter and comparing readings."),
            ("What is the least count of the converted ammeter?", "Least count = Range I / Total divisions N."),
            ("Can an ammeter be connected in parallel across a cell?", "No, it will short-circuit the cell and damage the meter."),
        ],
    },
    6: {
        "theory": (
            "A galvanometer of resistance G and full-scale current Ig is converted into a voltmeter of range V "
            "by connecting a high resistance R in series: R = (V / Ig) - G."
        ),
        "viva": [
            ("How is a galvanometer converted into a voltmeter?", "By connecting a high resistance R in series with it."),
            ("What is the formula for series multiplier resistance R?", "R = (V / Ig) - G."),
            ("Why must a voltmeter have very high resistance?", "So it draws negligible current when connected in parallel."),
            ("What is the resistance of an ideal voltmeter?", "Infinity."),
            ("How is a voltmeter connected in a circuit?", "In parallel across the component whose potential difference is to be measured."),
            ("What happens if you increase the range of a voltmeter?", "A larger series resistance R is required."),
            ("How do you verify the converted voltmeter?", "By connecting it in parallel with a standard voltmeter and comparing readings."),
            ("What is the least count of the converted voltmeter?", "Least count = Range V / Total divisions N."),
            ("What happens if a voltmeter is connected in series?", "Total resistance becomes huge and circuit current drops to nearly zero."),
            ("Which has higher resistance: an ammeter or a voltmeter?", "A voltmeter has much higher resistance."),
        ],
    },
    7: {
        "theory": (
            "An electromagnet fed by AC mains attracts the sonometer wire twice per cycle, so string frequency "
            "n = 2 * f_AC. At resonance, n = (1 / 2L) * sqrt(T / m), giving f_AC = (1 / 4L) * sqrt(T / m)."
        ),
        "viva": [
            ("What is the standard frequency of AC mains in India?", "50 Hz."),
            ("What is the formula for AC frequency using a sonometer?", "f = (1 / 4L) * sqrt(T / m)."),
            ("Why does the sonometer wire vibrate at double the AC frequency (2f)?", "The electromagnet attracts the soft-iron/steel wire twice in each AC cycle."),
            ("What type of wave is formed on the sonometer wire?", "Transverse stationary (standing) wave."),
            ("Why do we use a paper rider?", "To detect resonance: at resonance, amplitude is maximum and the rider falls off."),
            ("What is T in the formula?", "Tension in the wire, T = M * g (in Newtons)."),
            ("What is m in the formula?", "Linear mass density (mass per unit length) of the wire in kg/m."),
            ("Why is a step-down transformer used?", "To supply safe low AC voltage (6-12 V) to the electromagnet."),
            ("How does resonant length L change if tension T increases?", "L increases proportionally to sqrt(T)."),
            ("Why is a steel/iron wire used instead of copper for AC electromagnet?", "Steel/iron is ferromagnetic and gets attracted by the electromagnet."),
        ],
    },
    8: {
        "theory": (
            "For a concave mirror, mirror formula is 1/f = 1/v + 1/u, giving f = (u * v) / (u + v) "
            "(using magnitudes for a real image)."
        ),
        "viva": [
            ("What is the mirror formula?", "1/f = 1/v + 1/u."),
            ("What is the sign of focal length of a concave mirror?", "Negative (according to New Cartesian sign convention)."),
            ("What is parallax?", "Apparent shift in position of an object relative to another when the eye is moved sideways."),
            ("How do you know parallax is completely removed?", "The tips of the image needle and inverted image move together without separating."),
            ("Where should the object be placed to get a real, inverted image?", "Beyond the principal focus F."),
            ("At what object distance is the real image equal in size to the object?", "At u = 2f = R (Center of Curvature)."),
            ("What is the relation between focal length f and radius of curvature R?", "f = R / 2."),
            ("What is index error?", "The difference between actual distance and observed scale reading on the optical bench."),
            ("Why is a concave mirror used as a shaving mirror?", "When object is within F, it forms a magnified erect virtual image."),
            ("Does focal length of a mirror depend on the surrounding medium?", "No, reflection does not depend on refractive index of medium."),
        ],
    },
    9: {
        "theory": (
            "For a convex lens forming a real image, thin lens formula is 1/f = 1/v - 1/u. "
            "Using magnitudes, f = (u * v) / (u + v)."
        ),
        "viva": [
            ("What is the thin lens formula?", "1/f = 1/v - 1/u."),
            ("What is the sign of focal length of a convex lens?", "Positive."),
            ("What is the SI unit of power of a lens?", "Dioptre (D), where P = 1 / f(in metres)."),
            ("What is the minimum distance between object and real image for a convex lens?", "4f."),
            ("When does a convex lens form a virtual image?", "When the object is placed between the optical center O and focus F."),
            ("How does focal length of a lens change if immersed in water?", "Focal length increases because relative refractive index decreases."),
            ("Why do we keep the needles at the same height as the optical center?", "To ensure rays remain paraxial and images form cleanly on the axis."),
            ("What is the nature of the image formed on the other side when u > f?", "Real and inverted."),
            ("At what position of object is magnification equal to -1?", "At u = 2f (image forms at v = 2f)."),
            ("What is index correction?", "Correction applied to measured u and v to remove index error."),
        ],
    },
    10: {
        "theory": (
            "A convex mirror always forms a virtual image, so an auxiliary convex lens is used to converge rays "
            "at the mirror's center of curvature C. Distance between mirror and C gives R, and f = R / 2."
        ),
        "viva": [
            ("Why can't we find focal length of a convex mirror directly on an optical bench?", "Because it always forms a virtual image behind the mirror."),
            ("What is the formula for focal length of a convex mirror?", "f = R / 2."),
            ("What is the sign of focal length of a convex mirror?", "Positive."),
            ("What is the role of the auxiliary convex lens?", "It converges rays toward the center of curvature C of the convex mirror."),
            ("When do rays retrace their path from the convex mirror?", "When they strike the mirror normally (directed toward C)."),
            ("What type of image does a convex mirror always form?", "Virtual, erect, and diminished."),
            ("Give a practical use of a convex mirror.", "Rear-view mirror in vehicles due to its wide field of view."),
            ("What is the relation between R and f?", "Radius of curvature R = 2f."),
            ("Should the convex lens focal length be smaller or larger than the mirror's?", "Comparable or slightly smaller so real image forms comfortably."),
            ("How is parallax removed in this experiment?", "Between the object needle and its inverted image formed right above it."),
        ],
    },
    11: {
        "theory": (
            "A concave lens diverges light, so a convex lens forms a real image I1 that acts as a virtual object "
            "(distance u) for the concave lens, which shifts the final real image to I2 (distance v). "
            "Focal length f = (u * v) / (u - v)."
        ),
        "viva": [
            ("What is the sign of focal length of a concave lens?", "Negative."),
            ("Why do we need an auxiliary convex lens here?", "Because a concave lens alone forms a virtual image of a real object."),
            ("What is the lens formula used?", "1/f = 1/v - 1/u, giving f = (u*v)/(u - v)."),
            ("What is a virtual object?", "Converging rays directed toward a point behind the concave lens."),
            ("Does the concave lens shift the image closer or farther?", "Farther away from the lens (because it diverges the converging rays)."),
            ("What is the power of a concave lens?", "Negative (diverging lens)."),
            ("Which eye defect is corrected using a concave lens?", "Myopia (nearsightedness)."),
            ("Why must the convex lens have a shorter focal length than the concave lens?", "So the combination remains converging and forms a real image."),
            ("What is the SI unit of focal length?", "Metre (or centimetre in lab measurements)."),
            ("How is parallax removed?", "Between the image needle and the final inverted real image I2."),
        ],
    },
    12: {
        "theory": (
            "When light passes through a prism of angle A, deviation delta = i + e - A. At minimum deviation dm, "
            "i = e and refractive index mu = sin((A + dm)/2) / sin(A/2)."
        ),
        "viva": [
            ("What is the formula for refractive index of a prism?", "mu = sin((A + dm)/2) / sin(A/2)."),
            ("What is angle of prism A for a standard equilateral glass prism?", "60 degrees."),
            ("Define angle of deviation (delta).", "The angle between the incident ray and the emergent ray."),
            ("What happens at minimum deviation (dm)?", "Angle of incidence equals angle of emergence (i = e) and ray inside is parallel to base."),
            ("What is the shape of the i vs delta graph?", "A U-shaped (parabolic-like) curve with a single minimum at dm."),
            ("Does refractive index depend on wavelength (color) of light?", "Yes, violet bends more than red (dispersion)."),
            ("What is the typical refractive index of crown glass?", "About 1.50 to 1.52."),
            ("Does refractive index have any unit?", "No, it is a dimensionless ratio."),
            ("Why should pins be fixed vertically at least 5 cm apart?", "To trace the ray direction accurately without parallax."),
            ("What is Snell's Law?", "n1 * sin(i) = n2 * sin(r)."),
        ],
    },
    13: {
        "theory": (
            "A glass slab shifts the apparent position of an object upward due to refraction. "
            "Refractive index mu = Real Depth / Apparent Depth = (R3 - R1) / (R3 - R2)."
        ),
        "viva": [
            ("What is the formula for refractive index using a travelling microscope?", "mu = (R3 - R1) / (R3 - R2)."),
            ("What is Real Depth in this experiment?", "R3 - R1 (actual thickness of the glass slab)."),
            ("What is Apparent Depth?", "R3 - R2 (apparent thickness seen through the slab)."),
            ("Why is lycopodium powder sprinkled on top of the slab?", "To focus accurately on the top surface of the glass slab for reading R3."),
            ("What is the typical least count of a travelling microscope?", "0.001 cm (0.01 mm)."),
            ("What is backlash error?", "Play/lag in the screw threads when direction of rotation is reversed."),
            ("How do you avoid backlash error?", "Always turn the micrometer/rack-and-pinion screw in one direction only."),
            ("What is the normal shift produced by a glass slab?", "Shift = t * (1 - 1/mu)."),
            ("What is the typical refractive index of glass?", "About 1.5."),
            ("Why does the cross-mark appear raised when viewed through glass?", "Because light bends away from the normal when exiting glass into air."),
        ],
    },
    14: {
        "theory": (
            "A liquid drop between a convex lens and plane mirror forms a plano-concave liquid lens of focal length fl. "
            "1/fl = 1/f_comb - 1/fg, and refractive index of liquid mu = 1 + R / |fl|."
        ),
        "viva": [
            ("What shape does the liquid layer take between the convex lens and plane mirror?", "Plano-concave lens."),
            ("What is the formula for refractive index of the liquid?", "mu = 1 + R / |fl|."),
            ("How is focal length of the liquid lens (fl) found?", "1/fl = 1/f_comb - 1/fg."),
            ("Why is a plane mirror placed under the convex lens?", "To reflect light back so the object needle and its image coincide at focus."),
            ("What is the refractive index of pure water?", "Approximately 1.33."),
            ("Is f_comb larger or smaller than fg?", "Larger than fg, because the diverging liquid lens reduces total power."),
            ("What is R in the formula?", "Radius of curvature of the lower face of the convex lens."),
            ("What happens if air bubbles are trapped in the liquid?", "The image becomes distorted and blurred."),
            ("Why should only a few drops of liquid be used?", "To form a thin plano-concave layer without overflowing."),
            ("Does this method work for opaque liquids?", "No, the liquid must be transparent."),
        ],
    },
    15: {
        "theory": (
            "In forward bias, P-side is connected to positive and N-side to negative of DC supply. "
            "Current follows Shockley's equation I = I0 * (e^(V / n*VT) - 1) and rises sharply after knee voltage (~0.7 V for Si)."
        ),
        "viva": [
            ("What is forward biasing of a P-N junction diode?", "Connecting P-type to positive (+) and N-type to negative (-) terminal of battery."),
            ("What happens to the depletion layer width in forward bias?", "It decreases."),
            ("What is knee (cut-in) voltage for a Silicon diode?", "Approximately 0.7 V (0.3 V for Germanium)."),
            ("Which meter measures forward current?", "Milliammeter (mA)."),
            ("Why does current remain very small below 0.7 V?", "Because the potential barrier opposes majority carrier flow until V exceeds knee voltage."),
            ("What is dynamic (AC) resistance of a diode?", "rd = dV / dI in the forward conducting region."),
            ("Why is a series resistor connected with the diode?", "To limit current and protect the diode from overheating/burning."),
            ("Who are the majority charge carriers in P-type and N-type semiconductors?", "Holes in P-type and electrons in N-type."),
            ("Is the forward I-V graph linear or non-linear?", "Non-linear (exponential rise after knee voltage)."),
            ("Give one application of a P-N junction diode.", "Rectifier (converting AC to DC)."),
        ],
    },
    16: {
        "theory": (
            "In reverse bias, P-side is connected to negative and N-side to positive. Only a tiny reverse saturation "
            "current (microamperes) flows due to minority carriers until reverse breakdown voltage is reached."
        ),
        "viva": [
            ("What is reverse biasing of a P-N junction diode?", "Connecting P-type to negative (-) and N-type to positive (+) terminal."),
            ("What happens to the depletion layer width in reverse bias?", "It increases."),
            ("Which meter measures reverse current and why?", "Microammeter (uA), because reverse saturation current is very small."),
            ("What causes the small reverse saturation current?", "Flow of minority charge carriers."),
            ("What is reverse breakdown voltage?", "The reverse voltage at which current suddenly increases sharply."),
            ("What are the two types of reverse breakdown?", "Zener breakdown and Avalanche breakdown."),
            ("What is the resistance of an ideal diode in reverse bias?", "Infinite (acts as an open switch)."),
            ("How does reverse saturation current change with temperature?", "It increases rapidly with increase in temperature."),
            ("Name a diode specially designed to operate in reverse breakdown.", "Zener diode (used as voltage regulator)."),
            ("Why is reverse bias current much smaller than forward bias current?", "Because reverse current is due to minority carriers only."),
        ],
    },
}
