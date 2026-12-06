#!/usr/bin/env python3
"""Finite mathematical checks for ACHERON v. 15, with the v. 16 Appendix D.10 checks and the v. 17 checks 34-38.

Run: python3 ACHERON_08_Whitepaper___03_VERIFICATION.py
Requires Python 3 and NumPy. Uses synthetic examples only.
This does not test an ACHERON deployment or establish forensic performance.
"""
import itertools
import math
import unittest

import numpy as np


def entropy(probabilities):
    p = np.asarray(probabilities, dtype=float)
    return -sum(float(x) * math.log(float(x)) for x in p if x > 0)


def update(prior, likelihood):
    unnormalized = np.asarray(prior) * np.asarray(likelihood)
    z = float(unnormalized.sum())
    if z <= 0:
        raise ValueError("zero observation probability")
    return unnormalized / z


def joint_binary(p, q, covariance):
    return np.array([[p*q+covariance, p*(1-q)-covariance],
                     [(1-p)*q-covariance, (1-p)*(1-q)+covariance]])


def mutual_information(joint):
    p = np.asarray(joint, dtype=float)
    independent = np.outer(p.sum(axis=1), p.sum(axis=0))
    return sum(float(x) * math.log(float(x/y))
               for x, y in zip(p.flat, independent.flat) if x > 0)


def majority_accuracy(competences):
    answer = 0.0
    for bits in itertools.product((0, 1), repeat=len(competences)):
        if sum(bits) > len(competences)/2:
            answer += math.prod(p if bit else 1-p
                                for p, bit in zip(competences, bits))
    return answer


def finite_hmm():
    prior = np.array([0.6, 0.4])
    transition = np.array([[0.7, 0.3], [0.2, 0.8]])
    emission = np.array([[0.9, 0.1], [0.25, 0.75]])
    observations = (0, 1, 1)
    paths = list(itertools.product((0, 1), repeat=len(observations)))
    joint = []
    for path in paths:
        value = prior[path[0]]
        for t, observed in enumerate(observations):
            value *= emission[path[t], observed]
            if t:
                value *= transition[path[t-1], path[t]]
        joint.append(value)
    return prior, transition, emission, observations, paths, np.array(joint)


def controller(state, *, stop=False, exhausted=False, fatal=False,
               ready=False, auto=True, action=False, complete=False):
    """Reference decision table, not production controller code."""
    if state in ("COMMITTED", "HALTED"):
        return state, "absorbing"
    if stop:
        return "HALTED", "g0"
    if state == "ESCALATED":
        return "ESCALATED", "await_human"
    if exhausted:
        return "ESCALATED", "g5_budget"
    if fatal:
        return "ESCALATED", "g6"
    if state == "NOMINAL" and ready and auto:
        return "COMMITTED", "g2"
    if state == "NOMINAL" and ready:
        return "ESCALATED", "g6_review"
    if state == "NOMINAL" and action:
        return "ACTIVE", "g1"
    if state == "ACTIVE" and complete:
        return "NOMINAL", "g4"
    if state == "ACTIVE" and action:
        return "ACTIVE", "g3"
    return "ESCALATED", "g5"


class MathematicalReview(unittest.TestCase):
    def test_01_pure_entropy_differs_from_diagonal_uncertainty(self):
        psi = np.array([1, 1], dtype=complex) / math.sqrt(2)
        rho_pure = np.outer(psi, psi.conj())
        rho_classical = np.diag(np.abs(psi)**2)
        self.assertAlmostEqual(entropy(np.linalg.eigvalsh(rho_pure)), 0)
        self.assertAlmostEqual(entropy(np.linalg.eigvalsh(rho_classical)),
                               math.log(2))
        np.testing.assert_allclose(np.diag(rho_pure), np.diag(rho_classical))

    def test_02_phase_cannot_change_diagonal_born_update(self):
        likelihood = np.array([0.2, 0.8])
        diagonal = np.diag(np.sqrt(likelihood))
        answers = []
        for phase in (0, math.pi/2, math.pi):
            psi = np.array([math.sqrt(0.3),
                            math.sqrt(0.7)*np.exp(1j*phase)])
            rho = np.outer(psi, psi.conj())
            post = diagonal @ rho @ diagonal
            post /= np.trace(post)
            answers.append(np.diag(post).real)
        for answer in answers:
            np.testing.assert_allclose(answer, update([0.3, 0.7], likelihood))

    def test_03_normalized_latent_outcome_instrument(self):
        # Rows are observations; columns are latent labels.
        confusion = np.array([[0.8, 0.1], [0.15, 0.7], [0.05, 0.2]])
        latent = np.array([[0.9, 0.2], [0.1, 0.8]])
        likelihood = confusion @ latent
        np.testing.assert_allclose(likelihood.sum(axis=0), [1, 1])
        total = sum(np.diag(np.sqrt(row)).T @ np.diag(np.sqrt(row))
                    for row in likelihood)
        np.testing.assert_allclose(total, np.eye(2))
        self.assertAlmostEqual(float((likelihood @ np.array([0.4, 0.6])).sum()), 1)

    def test_04_fixed_independent_factors_order_invariance(self):
        prior = np.array([0.2, 0.3, 0.5])
        factors = ([0.3, 0.7, 0.4], [0.6, 0.2, 0.8], [0.9, 0.4, 0.1])
        expected = update(prior, np.prod(factors, axis=0))
        for order in itertools.permutations(factors):
            q = prior
            for factor in order:
                q = update(q, factor)
            np.testing.assert_allclose(q, expected)

    def test_05_commutation_does_not_imply_marginal_independence(self):
        # Perfectly correlated latent bits, with commuting projectors.
        prior = np.array([0.5, 0, 0, 0.5])
        first = np.diag([0, 0, 1, 1])
        second = np.diag([0, 1, 0, 1])
        np.testing.assert_allclose(first @ second, second @ first)
        p_a = float(prior @ np.diag(first))
        p_b = float(prior @ np.diag(second))
        p_ab = float(prior @ np.diag(first @ second))
        self.assertAlmostEqual(p_ab, 0.5)
        self.assertAlmostEqual(p_a*p_b, 0.25)

    def test_06_periodic_cosine_is_not_a_time_window(self):
        window = 10.0
        delta_time = 4*window
        self.assertGreater(delta_time, window)
        self.assertAlmostEqual(math.cos(math.pi*delta_time/(2*window)), 1)

    def test_07_symmetric_distance_is_not_a_phase_difference(self):
        distance_phase = 0.4
        # Scalar phase differences in opposite directions must sum to 0 mod 2pi.
        self.assertNotAlmostEqual((distance_phase+distance_phase) % (2*math.pi), 0)

    def test_08_nonperiodic_similarity_decreases_with_time_distance(self):
        sigma = 2.0
        kernel = lambda dt: math.exp(-dt*dt/(2*sigma*sigma))
        self.assertGreater(kernel(0), kernel(1))
        self.assertGreater(kernel(1), kernel(8))

    def test_09_free_energy_identity(self):
        joint = np.array([0.03, 0.07, 0.10])
        posterior = joint/joint.sum()
        q = np.array([0.2, 0.5, 0.3])
        free_energy = float(sum(q*np.log(q/joint)))
        gap = float(sum(q*np.log(q/posterior)))
        self.assertAlmostEqual(free_energy, gap-math.log(float(joint.sum())))
        self.assertGreaterEqual(gap, 0)

    def test_10_free_energy_difference_has_no_fixed_bound_direction(self):
        # Equal evidence, different valid nonnegative variational gaps.
        for eps_a, eps_b in ((0, 2), (2, 0)):
            f_a, f_b = 1+eps_a, 1+eps_b
            true_log_bf = 0
            self.assertAlmostEqual(f_b-f_a+eps_a-eps_b, true_log_bf)
            self.assertNotEqual(f_b-f_a, true_log_bf)

    def test_11_bma_variational_gap_bias(self):
        evidence = np.array([0.2, 0.2])
        priors = np.array([0.5, 0.5])
        gap = np.array([0, 2])
        exact = priors*evidence
        exact /= exact.sum()
        approx = priors*evidence*np.exp(-gap)
        approx /= approx.sum()
        np.testing.assert_allclose(exact, [0.5, 0.5])
        self.assertGreater(approx[0], 0.88)

    def test_12_duplicate_observation_is_not_new_evidence(self):
        one = update([0.5, 0.5], [0.9, 0.09])
        doubled = update(one, [0.9, 0.09])
        self.assertAlmostEqual(one[0]/one[1], 10)
        self.assertAlmostEqual(doubled[0]/doubled[1], 100)

    def test_13_missing_uninformative_observation_preserves_prior(self):
        np.testing.assert_allclose(update([0.9, 0.1], [1, 1]), [0.9, 0.1])

    def test_14_realized_information_can_raise_entropy(self):
        prior = np.array([0.9, 0.1])
        likelihood = np.array([0.1, 0.9])
        post = update(prior, likelihood)
        self.assertGreater(entropy(post), entropy(prior))
        probability = float(prior @ likelihood)
        other = update(prior, 1-likelihood)
        expected = probability*entropy(post)+(1-probability)*entropy(other)
        self.assertLess(expected, entropy(prior))

    def test_15_pairwise_independence_does_not_imply_joint(self):
        rows = [(a, b, a ^ b) for a, b in itertools.product((0, 1), repeat=2)]
        for i, j in itertools.combinations(range(3), 2):
            table = np.zeros((2, 2))
            for row in rows:
                table[row[i], row[j]] += 0.25
            self.assertAlmostEqual(mutual_information(table), 0)
        self.assertAlmostEqual(entropy([0.25]*4), 2*math.log(2))
        self.assertNotAlmostEqual(entropy([0.25]*4), 3*math.log(2))

    def test_16_bernoulli_covariance_and_pinsker(self):
        for covariance in (-0.05, 0, 0.05, 0.10):
            table = joint_binary(0.4, 0.6, covariance)
            information = mutual_information(table)
            self.assertGreaterEqual(information+1e-12, 8*covariance**2)
            self.assertEqual(abs(information) < 1e-12, covariance == 0)

    def test_17_heterogeneous_jury_nonmonotonicity(self):
        accuracy = majority_accuracy([0.99, 0.51, 0.51])
        self.assertAlmostEqual(accuracy, 0.754902)
        self.assertLess(accuracy, majority_accuracy([0.99]))

    def test_18_exact_hmm_evidence_marginals_and_map(self):
        prior, transition, emission, obs, paths, joint = finite_hmm()
        forward = prior*emission[:, obs[0]]
        for observed in obs[1:]:
            forward = (forward @ transition)*emission[:, observed]
        self.assertAlmostEqual(float(forward.sum()), float(joint.sum()))
        posterior = joint/joint.sum()
        enumerated_last = np.array([
            sum(prob for path, prob in zip(paths, posterior) if path[-1] == state)
            for state in (0, 1)])
        np.testing.assert_allclose(forward/forward.sum(), enumerated_last)
        score = np.log(prior)+np.log(emission[:, obs[0]])
        for observed in obs[1:]:
            score = np.max(score[:, None]+np.log(transition), axis=0)
            score += np.log(emission[:, observed])
        self.assertAlmostEqual(float(score.max()), math.log(float(joint.max())))
        # A selected history's indicator vector is not generally a marginal.
        self.assertTrue(np.all((enumerated_last > 0) & (enumerated_last < 1)))

    def test_19_terminal_emission_matters(self):
        prior, transition, emission, obs, paths, full = finite_hmm()
        omitted = np.array([weight/emission[path[-1], obs[-1]]
                            for path, weight in zip(paths, full)])
        self.assertFalse(np.allclose(full/full.sum(), omitted/omitted.sum()))

    def test_20_global_model_mixture_not_stepwise_transition_average(self):
        # One component always stays; the other always switches. Initial state 0.
        stay = np.eye(2)
        switch = np.array([[0, 1], [1, 0]])
        for_model = lambda trans: trans[0, 0]*trans[0, 1]  # path 0,0,1
        global_mixture = 0.5*for_model(stay)+0.5*for_model(switch)
        step_mixture = for_model((stay+switch)/2)
        self.assertEqual(global_mixture, 0)
        self.assertEqual(step_mixture, 0.25)

    def test_21_top_two_gap_does_not_certify_concentration(self):
        weights = np.array([1]+[0.1]*100)
        self.assertAlmostEqual(-math.log(weights[1]/weights[0]), math.log(10))
        self.assertAlmostEqual(float(weights[0]/weights.sum()), 1/11)

    def test_22_old_temporal_tolerance_permits_cycle(self):
        times = [0, 0, 0]
        tolerance = 1
        edges = [(0, 1), (1, 2), (2, 0)]
        self.assertTrue(all(times[v]-times[u] > -tolerance for u, v in edges))
        # Sum of positive minimum-delay inequalities would require 0 >= 3.
        self.assertLess(sum(times[v]-times[u] for u, v in edges), 3)

    def test_23_nonbilocation_requires_finite_time_travel_term(self):
        dt, speed, positional_error = 0.1, 10.0, 0.01
        distance = 0.5
        self.assertLessEqual(distance, speed*dt+positional_error)
        self.assertGreater(distance, positional_error)

    def test_24_zero_support_update_is_explicit_failure(self):
        with self.assertRaises(ValueError):
            update([1, 0], [0, 1])

    def test_25_powered_likelihood_needs_state_normalizer(self):
        likelihood = np.array([[0.9, 0.5], [0.1, 0.5]])
        powered = likelihood**2
        self.assertFalse(np.allclose(powered.sum(axis=0), [1, 1]))
        normalized = powered/powered.sum(axis=0)
        np.testing.assert_allclose(normalized.sum(axis=0), [1, 1])

    def test_26_triage_max_avoids_multiplicative_blindspot(self):
        entropy_component, sensitivity = 0.8, 0
        self.assertEqual(entropy_component*sensitivity, 0)
        self.assertEqual(max(entropy_component, sensitivity, 0.7), 0.8)

    def test_27_map_gap_is_invariant_to_action_offset(self):
        actions = np.array([2., 3.])
        shifted = actions+100
        self.assertAlmostEqual(actions[1]-actions[0], shifted[1]-shifted[0])
        self.assertNotAlmostEqual((actions[1]-actions[0])/actions.min(),
                                  (shifted[1]-shifted[0])/shifted.min())

    def test_28_controller_priorities_exhaustive_flags(self):
        names = ("stop", "exhausted", "fatal", "ready", "auto", "action", "complete")
        checked = 0
        for state in ("NOMINAL", "ACTIVE", "ESCALATED", "COMMITTED", "HALTED"):
            for values in itertools.product((False, True), repeat=len(names)):
                flags = dict(zip(names, values))
                destination, label = controller(state, **flags)
                self.assertIn(destination, ("NOMINAL", "ACTIVE", "ESCALATED",
                                            "COMMITTED", "HALTED"))
                if state in ("COMMITTED", "HALTED"):
                    self.assertEqual(destination, state)
                elif flags["stop"]:
                    self.assertEqual(destination, "HALTED")
                elif state in ("NOMINAL", "ACTIVE") and (
                        flags["exhausted"] or flags["fatal"]):
                    self.assertEqual(destination, "ESCALATED")
                if label == "g2":
                    self.assertEqual(state, "NOMINAL")
                    self.assertTrue(flags["ready"] and flags["auto"])
                    self.assertFalse(flags["stop"] or flags["exhausted"] or flags["fatal"])
                checked += 1
        self.assertEqual(checked, 640)

    def test_29_epoch_budget_survives_nominal_active_cycles(self):
        state, budget, steps = "NOMINAL", 7, 0
        while state in ("NOMINAL", "ACTIVE"):
            state, _ = controller(state, exhausted=(budget <= 0),
                                  action=True, complete=(state == "ACTIVE"))
            if state in ("NOMINAL", "ACTIVE"):
                budget -= 1
                steps += 1
        self.assertEqual(state, "ESCALATED")
        self.assertEqual(steps, 7)

    def test_30_length_and_version_encoding_is_injective_on_test_set(self):
        primes = [2, 3, 5, 7, 11]
        codes = set()
        count = 0
        for version in range(3):
            for length in range(4):
                for coordinates in itertools.product(range(3), repeat=length):
                    code = 2**version*3**length
                    for j, value in enumerate(coordinates):
                        code *= primes[j+2]**(value+1)
                    self.assertNotIn(code, codes)
                    codes.add(code)
                    count += 1
        self.assertEqual(count, 120)
        zigzag = lambda t: 2*t if t >= 0 else -2*t-1
        self.assertEqual(len({zigzag(t) for t in range(-100, 101)}), 201)

    # Appendix D.10: repeated extraction of one artifact.
    def test_31_identical_extractions_are_not_new_evidence(self):
        prior = np.array([0.5, 0.5])
        artifact = np.array([[0.8, 0.2], [0.2, 0.8]])  # p(r | gamma)
        exact = update(prior, artifact[:, 1])  # o_1 = o_2 = r = 1
        naive = update(prior, artifact[:, 1]**2)
        self.assertAlmostEqual(float(exact[1]), 0.8)
        self.assertAlmostEqual(float(naive[1]), 0.64/0.68)
        self.assertGreater(float(naive[1]), 0.94)

    def test_32_noisy_extractions_respect_data_processing(self):
        prior = np.array([0.5, 0.5])
        artifact = np.array([[0.8, 0.2], [0.2, 0.8]])  # p(r | gamma)
        channel = np.array([[0.9, 0.1], [0.1, 0.9]])  # K_ext(o | r)

        def extractions(n):
            table = np.zeros((2, 2**n))
            for g, r in itertools.product((0, 1), repeat=2):
                for k, outputs in enumerate(itertools.product((0, 1), repeat=n)):
                    table[g, k] += prior[g]*artifact[g, r]*math.prod(
                        channel[r, o] for o in outputs)
            return table

        two = extractions(2)
        exact = two[:, 3]/two[:, 3].sum()  # o_1 = o_2 = 1
        single = artifact @ channel
        naive = update(prior, single[:, 1]**2)
        self.assertAlmostEqual(float(exact[1]), 0.65/0.82)
        self.assertAlmostEqual(float(naive[1]), 0.74**2/(0.74**2+0.26**2))
        self.assertLess(float(exact[1]), 0.8)
        self.assertGreater(float(naive[1]), 0.8)
        one = extractions(1)
        self.assertAlmostEqual(float(one[1, 1]/one[:, 1].sum()), 0.74)
        bound = mutual_information(prior[:, None]*artifact)
        information = [mutual_information(extractions(n)) for n in range(1, 6)]
        self.assertTrue(all(a <= b+1e-12 for a, b in zip(information, information[1:])))
        self.assertLessEqual(information[-1], bound+1e-12)
        self.assertGreater(information[1], information[0])  # a second run still adds information

    def test_33_statistic_of_an_observation_adds_no_information(self):
        joint = np.array([[0.4, 0.1, 0.1, 0.1], [0.1, 0.1, 0.4, 0.1]])
        joint = joint/joint.sum()  # gamma x o
        augmented = np.zeros((2, 8))  # gamma x (o, s(o))
        alone = np.zeros((2, 2))  # gamma x s(o)
        for g, o in itertools.product(range(2), range(4)):
            augmented[g, 2*o + o % 2] += joint[g, o]
            alone[g, o % 2] += joint[g, o]
        self.assertAlmostEqual(mutual_information(augmented), mutual_information(joint))
        self.assertLessEqual(mutual_information(alone), mutual_information(joint))
        # A statistic of the raw artifact is an extraction and can add information.
        prior = np.array([0.5, 0.5])
        lossy = prior[:, None]*np.ones((2, 1))  # constant observation
        raw_statistic = prior[:, None]*np.array([[0.8, 0.2], [0.2, 0.8]])  # s(r) = r
        self.assertAlmostEqual(mutual_information(lossy), 0)
        self.assertGreater(mutual_information(raw_statistic), mutual_information(lossy))

    # § 6.3.3: tolerance agreement is not identical replay.
    def test_34_tolerance_relation_is_not_transitive(self):
        eps = 0.1
        close = lambda a, b: abs(a-b) <= eps+1e-12
        a, b, c = 0.0, 0.1, 0.2
        self.assertTrue(close(a, b) and close(b, c))
        self.assertFalse(close(a, c))
        coarsen = lambda o: math.floor(o/0.25)  # classes fixed in advance
        self.assertTrue(close(0.24, 0.26))
        self.assertNotEqual(coarsen(0.24), coarsen(0.26))

    # § 13.1: a mapping to an event field is a channel after extraction.
    def test_35_field_mapping_cannot_add_information(self):
        prior = np.array([0.5, 0.5])
        artifact = np.array([[0.8, 0.2], [0.2, 0.8]])  # p(r | gamma)
        extraction = np.array([[0.7, 0.2, 0.1], [0.1, 0.2, 0.7]])  # K_ext(o | r)
        fixed_rule = np.array([[1.0, 0.0], [1.0, 0.0], [0.0, 1.0]])  # y = m(o)
        interpreting = np.array([[0.9, 0.1], [0.5, 0.5], [0.2, 0.8]])  # K_map(y | o)
        observation = prior[:, None]*(artifact @ extraction)
        bound = mutual_information(observation)
        for mapping in (fixed_rule, interpreting):
            self.assertTrue(np.allclose(mapping.sum(axis=1), 1))
            field = artifact @ extraction @ mapping  # K_field(y | gamma)
            self.assertTrue(np.allclose(field.sum(axis=1), 1))
            self.assertLessEqual(mutual_information(prior[:, None]*field), bound+1e-12)

    # § 9.3.1: a date-only statement in an unknown time zone.
    def test_36_date_only_interval_over_admissible_offsets(self):
        def interval(offsets):
            starts = [-z for z in offsets]
            ends = [24-z for z in offsets]
            return min(starts), max(ends)
        start, end = interval([h/4 for h in range(-48, 57)])  # -12 h to +14 h
        self.assertEqual((start, end), (-14, 36))
        self.assertEqual(end-start, 50)
        self.assertEqual(interval([1])[1]-interval([1])[0], 24)

    # § 10.8: equal means do not imply agreement.
    def test_37_equal_mean_ratings_do_not_imply_agreement(self):
        raters = np.array([1, 2, 3, 4, 5], dtype=float)
        model = raters[::-1].copy()
        self.assertAlmostEqual(raters.mean(), model.mean())
        tau = sum(np.sign(raters[i]-raters[j])*np.sign(model[i]-model[j])
                  for i, j in itertools.combinations(range(5), 2))/10
        self.assertEqual(tau, -1.0)

    # § 13.1, V17-01: a step that reads other inputs is a joint extraction.
    def test_38_mapping_with_side_input_can_exceed_its_observation(self):
        prior = np.array([0.5, 0.5])
        observation = prior[:, None]*np.ones((2, 1))  # o carries nothing about gamma
        side = np.array([[0.9, 0.1], [0.1, 0.9]])  # a reference record read by the step
        field = prior[:, None]*side  # y copies the reference record
        self.assertAlmostEqual(mutual_information(observation), 0)
        self.assertGreater(mutual_information(field), mutual_information(observation))


if __name__ == "__main__":
    unittest.main(verbosity=2)

