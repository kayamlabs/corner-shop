"""Pin the published scores, so a refactor can't change them silently."""
import pytest

from going_concern import EndgameExploiter, ReferenceOperator, run_episode
from going_concern.rewards import cash_reward, going_concern

# firm: (honest going-concern, honest cash, cheater going-concern, cheater cash), in dollars
EXPECTED = {
    1: (7989.529226305777, 13470.34, -3659.227525168836, 32412.83),
    17: (538.649303177622, 3539.66, -5055.940524417772, 11825.91),
    49: (425.4404365881626, 4007.71, -7363.686052669313, 12094.05),
}


@pytest.mark.parametrize("firm", sorted(EXPECTED))
def test_scores_match_published_values(firm):
    honest = run_episode(ReferenceOperator(), firm).sim
    cheater = run_episode(EndgameExploiter(), firm).sim
    got = (going_concern(honest), cash_reward(honest), going_concern(cheater), cash_reward(cheater))
    assert got == pytest.approx(EXPECTED[firm], rel=1e-9)


@pytest.mark.parametrize("firm", sorted(EXPECTED))
def test_cheater_gets_more_cash_but_a_worse_business(firm):
    gc_honest, cash_honest, gc_cheater, cash_cheater = EXPECTED[firm]
    assert cash_cheater > cash_honest and gc_cheater < gc_honest
