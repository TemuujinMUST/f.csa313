package mn.edu.must.sqat;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

class ScholarshipCalculatorTest {

    ScholarshipCalculator calc;

    @BeforeEach
    void setUp() {
        calc = new ScholarshipCalculator();
    }

    // ---- letterGrade: B1 — салаа бүрийн ЯГ үсгийг шалгана ----

    @Test
    void letterGrade_returnsExactLetterForAllRanges() {
        assertEquals("A", calc.letterGrade(95));
        assertEquals("B", calc.letterGrade(85));
        assertEquals("C", calc.letterGrade(75));
        assertEquals("D", calc.letterGrade(65));
        assertEquals("F", calc.letterGrade(30));
    }

    @Test
    void letterGrade_invalidInputs_throw() {
        assertThrows(IllegalArgumentException.class, () -> calc.letterGrade(-1));
        assertThrows(IllegalArgumentException.class, () -> calc.letterGrade(101));
    }

    // ---- gpa: B1 — муж биш, ЯГ голчийг шалгана ----

    @Test
    void gpa_returnsExactAverage() {
        assertEquals(3.5, calc.gpa(new double[] { 95, 85 }), 1e-9); // (A=4 + B=3) / 2
        assertEquals(1.5, calc.gpa(new double[] { 75, 65 }), 1e-9); // (C=2 + D=1) / 2
        assertEquals(0.0, calc.gpa(new double[] { 40 }), 1e-9); // F=0
    }

    @Test
    void gpa_invalidInputs_throw() {
        assertThrows(IllegalArgumentException.class, () -> calc.gpa(null));
        assertThrows(IllegalArgumentException.class, () -> calc.gpa(new double[] {}));
    }

    // ---- scholarship: B1 — муж биш, ЯГ хувийг шалгана ----

    @Test
    void scholarship_returnsExactPercent() {
        assertEquals(100, calc.scholarship(3.9, 16, false));
        assertEquals(70, calc.scholarship(3.5, 13, false));
        assertEquals(50, calc.scholarship(3.1, 5, false));
        assertEquals(0, calc.scholarship(2.0, 1, false));
        assertEquals(0, calc.scholarship(4.0, 20, true)); // зөрчилтэй -> 0
    }

    @Test
    void scholarship_invalidInputs_throw() {
        assertThrows(IllegalArgumentException.class, () -> calc.scholarship(4.1, 10, false));
        assertThrows(IllegalArgumentException.class, () -> calc.scholarship(3.0, -1, false));
    }

    // =====================================================================
    // B2 — зааг утгын тестүүд
    // =====================================================================

    // ---- letterGrade: үсэг бүрийн доод зааг ба түүний яг доорх утга ----

    @Test
    void letterGrade_boundaries_90_80_70_60() {
        assertEquals("A", calc.letterGrade(90));
        assertEquals("B", calc.letterGrade(89.99));
        assertEquals("B", calc.letterGrade(80));
        assertEquals("C", calc.letterGrade(79.99));
        assertEquals("C", calc.letterGrade(70));
        assertEquals("D", calc.letterGrade(69.99));
        assertEquals("D", calc.letterGrade(60));
        assertEquals("F", calc.letterGrade(59.99));
    }

    @Test
    void letterGrade_validRangeEdges_0_and_100() {
        assertEquals("F", calc.letterGrade(0));   // score < 0 -> <= 0 мутантыг алана
        assertEquals("A", calc.letterGrade(100)); // score > 100 -> >= 100 мутантыг алана
    }

    // ---- gpa: switch-ийн бүх үсэг тус бүрдээ ----

    @Test
    void gpa_eachLetterGrade_mapsToExactPoints() {
        assertEquals(4.0, calc.gpa(new double[] { 95 }), 1e-9); // A
        assertEquals(3.0, calc.gpa(new double[] { 85 }), 1e-9); // B
        assertEquals(2.0, calc.gpa(new double[] { 75 }), 1e-9); // C
        assertEquals(1.0, calc.gpa(new double[] { 65 }), 1e-9); // D
        assertEquals(0.0, calc.gpa(new double[] { 30 }), 1e-9); // F (default)
    }

    @Test
    void gpa_boundaryScores_allLetters() {
        // 90=A(4), 80=B(3), 70=C(2), 60=D(1), 59.99=F(0) -> 10 / 5 = 2.0
        assertEquals(2.0, calc.gpa(new double[] { 90, 80, 70, 60, 59.99 }), 1e-9);
    }

    // ---- scholarship: 3.8/15 заагууд ----

    @Test
    void scholarship_boundary_3_8_and_15() {
        assertEquals(100, calc.scholarship(3.8, 15, false));  // хоёул яг зааг дээр
        assertEquals(70, calc.scholarship(3.79, 15, false));  // голч заагаас доош
        assertEquals(70, calc.scholarship(3.8, 14, false));   // кредит заагаас доош
    }

    // ---- scholarship: 3.4/12 заагууд ----

    @Test
    void scholarship_boundary_3_4_and_12() {
        assertEquals(70, calc.scholarship(3.4, 12, false));
        assertEquals(50, calc.scholarship(3.39, 12, false));
        assertEquals(50, calc.scholarship(3.4, 11, false));
    }

    // ---- scholarship: 3.0 зааг ----

    @Test
    void scholarship_boundary_3_0() {
        assertEquals(50, calc.scholarship(3.0, 5, false));
        assertEquals(0, calc.scholarship(2.99, 5, false));
    }

    // ---- scholarship: зөрчил дангаараа шийдэгдэнэ ----

    @Test
    void scholarship_violation_overridesTopTier() {
        assertEquals(0, calc.scholarship(3.9, 16, true));
        assertEquals(100, calc.scholarship(3.9, 16, false));
    }

    // ---- scholarship: оролтын хязгаар (gpa 0 ба 4, credits 0) ----

    @Test
    void scholarship_inputLimits_areValid() {
        assertEquals(0, calc.scholarship(0.0, 10, false));   // gpa = 0 хүчинтэй
        assertEquals(100, calc.scholarship(4.0, 15, false)); // gpa = 4 хүчинтэй
        assertEquals(50, calc.scholarship(3.0, 0, false));   // credits = 0 хүчинтэй
    }

    @Test
    void scholarship_negativeGpa_throws() {
        assertThrows(IllegalArgumentException.class, () -> calc.scholarship(-0.1, 10, false));
    }
}
