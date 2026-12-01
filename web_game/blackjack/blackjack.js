/**
 * CASINO BLACKJACK - Card Shop Edition
 * Full Engine with Realistic Audio, 5-Card Charlie, and Streamlined Wallet
 */

// --- SUITS & RANKS ---
const SUITS = [
    { name: 'clubs', symbol: '♣', color: 'black' },
    { name: 'diamonds', symbol: '♦', color: 'red' },
    { name: 'hearts', symbol: '♥', color: 'red' },
    { name: 'spades', symbol: '♠', color: 'black' }
];

const RANKS = [
    { name: 'A', value: 11, isAce: true },
    { name: '2', value: 2 },
    { name: '3', value: 3 },
    { name: '4', value: 4 },
    { name: '5', value: 5 },
    { name: '6', value: 6 },
    { name: '7', value: 7 },
    { name: '8', value: 8 },
    { name: '9', value: 9 },
    { name: '10', value: 10 },
    { name: 'J', value: 10 },
    { name: 'Q', value: 10 },
    { name: 'K', value: 10 }
];

class Card {
    constructor(rankObj, suitObj) {
        this.rank = rankObj.name;
        this.value = rankObj.value;
        this.isAce = rankObj.isAce || false;
        this.suit = suitObj.name;
        this.symbol = suitObj.symbol;
        this.color = suitObj.color;
        this.image = `cards_dataset/${this.rank}_of_${this.suit}.png`;
    }
}

class Deck {
    constructor(numDecks = 6) {
        this.numDecks = numDecks;
        this.cards = [];
        this.reset();
    }

    reset() {
        this.cards = [];
        for (let d = 0; d < this.numDecks; d++) {
            for (const suit of SUITS) {
                for (const rank of RANKS) {
                    this.cards.push(new Card(rank, suit));
                }
            }
        }
        this.shuffle();
    }

    shuffle() {
        for (let i = this.cards.length - 1; i > 0; i--) {
            const j = Math.floor(Math.random() * (i + 1));
            [this.cards[i], this.cards[j]] = [this.cards[j], this.cards[i]];
        }
    }

    draw() {
        if (this.cards.length < 12) {
            this.reset();
        }
        return this.cards.pop();
    }
}

// --- SOUND MANAGER ---
class SoundManager {
    constructor() {
        this.audioCache = {};
        this.files = {
            chip: 'chip_lay.ogg',
            slide1: 'bj_card-slide-1.ogg',
            slide2: 'bj_card-slide-2.ogg',
            slide5: 'bj_card-slide-5.ogg',
            slide6: 'bj_card-slide-6.ogg',
            place1: 'bj_card-place-1.ogg',
            place2: 'bj_card-place-2.ogg',
            place3: 'bj_card-place-3.ogg',
            fan: 'bj_card-fan-1.ogg',
            shove: 'bj_card-shove-2.ogg',
            coins: 'slot_coins.ogg'
        };

        for (const [key, path] of Object.entries(this.files)) {
            const audio = new Audio(path);
            audio.preload = 'auto';
            this.audioCache[key] = audio;
        }
    }

    play(key) {
        try {
            const original = this.audioCache[key];
            if (original) {
                const sound = original.cloneNode();
                sound.volume = 0.85;
                sound.play().catch(() => {});
            }
        } catch (e) {
            console.warn('Audio playback error', e);
        }
    }
}

// --- FORMAT HELPER ---
function formatCurrency(amount) {
    const fixed = Math.abs(amount).toFixed(2);
    const parts = fixed.split('.');
    return `$${parts[0]},${parts[1]}`;
}

function formatShortCurrency(amount) {
    return `$${Math.floor(amount).toLocaleString('en-US')}`;
}

// --- MAIN BLACKJACK ENGINE ---
class BlackjackEngine {
    constructor() {
        this.deck = new Deck(1);
        this.sounds = new SoundManager();

        // Default single cash balance: $100,000 USD
        this.cash = 100000;

        // Betting
        this.currentBet = 1000;
        this.lastBet = 1000;
        this.tableStake = 0;

        // Session Stats
        this.sessionProfit = 0;
        this.wins = 0;
        this.losses = 0;
        this.historyMultipliers = [0];

        // Cards & Hand state
        this.dealerCards = [];
        this.playerCards = [];
        this.dealerHoleCardHidden = true;

        // Game State: 'BETTING', 'PLAYING', 'DEALER_TURN', 'ROUND_OVER'
        this.state = 'BETTING';

        // Announcement texts
        this.mainAnnouncement = 'Place your stake and press DEAL.';
        this.subAnnouncement = '';
        this.announcementType = 'neutral';
        this.playerStatusText = 'YOU';
        this.playerStatusType = 'normal';

        this.initDOMElements();
        this.bindEvents();
        this.updateUI();
    }

    initDOMElements() {
        this.dom = {
            sidebarCashBadge: document.getElementById('sidebar-cash-badge'),
            betInput: document.getElementById('bet-input'),
            btnClear: document.getElementById('btn-clear'),
            quickChips: document.querySelectorAll('.btn-quick'),
            btnHalf: document.getElementById('btn-half'),
            btnDoubleBet: document.getElementById('btn-double-bet'),
            btnAllIn: document.getElementById('btn-all-in'),

            dispPlayerCash: document.getElementById('disp-player-cash'),
            btnRebet: document.getElementById('btn-rebet'),
            onTablePrimary: document.getElementById('on-table-primary'),
            onTableSecondary: document.getElementById('on-table-secondary'),
            btnPromptDouble: document.getElementById('btn-prompt-double'),
            sessionProfit: document.getElementById('session-profit'),
            sessionRecord: document.getElementById('session-record'),

            // Game Table
            historyStreak: document.getElementById('history-streak'),
            dealerScoreBadge: document.getElementById('dealer-score-badge'),
            dealerCards: document.getElementById('dealer-cards'),
            playerStatusBadge: document.getElementById('player-status-badge'),
            playerCards: document.getElementById('player-cards'),

            mainAnnouncement: document.getElementById('main-announcement'),
            subAnnouncement: document.getElementById('sub-announcement'),
            mainActionsGroup: document.getElementById('main-actions-group')
        };
    }

    bindEvents() {
        // Bet Input & Controls
        this.dom.betInput.addEventListener('input', (e) => {
            const val = parseInt(e.target.value.replace(/[^0-9]/g, ''), 10) || 0;
            this.currentBet = Math.min(val, this.cash);
            this.updateBetDisplay();
        });

        this.dom.btnClear.addEventListener('click', () => {
            this.currentBet = 0;
            this.dom.betInput.value = '';
            this.sounds.play('chip');
            this.updateBetDisplay();
        });

        this.dom.quickChips.forEach(btn => {
            btn.addEventListener('click', () => {
                const add = parseInt(btn.dataset.add, 10);
                if (this.currentBet + add <= this.cash) {
                    this.currentBet += add;
                } else {
                    this.currentBet = this.cash;
                }
                this.sounds.play('chip');
                this.updateBetDisplay();
            });
        });

        this.dom.btnHalf.addEventListener('click', () => {
            this.currentBet = Math.max(1, Math.floor(this.currentBet / 2));
            this.sounds.play('chip');
            this.updateBetDisplay();
        });

        this.dom.btnDoubleBet.addEventListener('click', () => {
            this.currentBet = Math.min(this.currentBet * 2, this.cash);
            this.sounds.play('chip');
            this.updateBetDisplay();
        });

        this.dom.btnAllIn.addEventListener('click', () => {
            this.currentBet = Math.floor(this.cash);
            this.sounds.play('chip');
            this.updateBetDisplay();
        });

        // REBET & Prompt Double
        this.dom.btnRebet.addEventListener('click', () => {
            if (this.state === 'BETTING' || this.state === 'ROUND_OVER') {
                this.currentBet = Math.min(this.lastBet, this.cash);
                this.sounds.play('chip');
                this.updateBetDisplay();
            }
        });

        this.dom.btnPromptDouble.addEventListener('click', () => {
            if (this.state === 'ROUND_OVER') {
                this.currentBet = Math.min(this.lastBet * 2, this.cash);
                this.sounds.play('chip');
                this.dealRound();
            }
        });
    }

    updateBetDisplay() {
        this.dom.betInput.value = this.currentBet > 0 ? this.currentBet : '';
        if (this.state === 'BETTING') {
            if (this.currentBet > 0) {
                this.dom.onTablePrimary.textContent = formatCurrency(this.currentBet);
                this.dom.onTableSecondary.textContent = 'Cash bet';
            } else {
                this.dom.onTablePrimary.textContent = 'Nothing yet';
                this.dom.onTableSecondary.textContent = 'Type an amount or use the buttons';
            }
            this.updateActionBar();
        }
    }

    calculateHand(cards) {
        let total = 0;
        let aces = 0;
        for (const card of cards) {
            total += card.value;
            if (card.isAce) aces++;
        }
        while (total > 21 && aces > 0) {
            total -= 10;
            aces--;
        }
        return { total, isSoft: aces > 0 };
    }

    // --- GAME PHASES & ACTIONS ---
    dealRound() {
        if (this.state !== 'BETTING' && this.state !== 'ROUND_OVER') return;

        if (this.currentBet <= 0) {
            alert('Please enter a valid bet amount!');
            return;
        }

        if (this.cash < this.currentBet) {
            alert('Not enough cash to place this bet!');
            return;
        }

        // Deduct bet immediately from cash in hand
        this.cash -= this.currentBet;
        this.tableStake = this.currentBet;
        this.lastBet = this.currentBet;
        this.dom.btnPromptDouble.style.display = 'none';

        // Play sounds
        this.sounds.play('chip');
        this.sounds.play('fan');

        // Draw initial 2 cards for Player & Dealer
        this.playerCards = [this.deck.draw(), this.deck.draw()];
        this.dealerCards = [this.deck.draw(), this.deck.draw()];
        this.dealerHoleCardHidden = true;

        this.state = 'PLAYING';
        this.mainAnnouncement = 'Hit or stand?';
        this.subAnnouncement = '';
        this.announcementType = 'neutral';
        this.playerStatusType = 'normal';

        setTimeout(() => this.sounds.play('slide1'), 150);
        setTimeout(() => this.sounds.play('place2'), 350);

        this.updateUI();

        // Check Natural Blackjacks immediately
        const pHand = this.calculateHand(this.playerCards);
        const dHand = this.calculateHand(this.dealerCards);

        if (pHand.total === 21) {
            setTimeout(() => {
                this.dealerHoleCardHidden = false;
                this.sounds.play('place3');
                this.evaluateRound();
            }, 800);
        } else if (dHand.total === 21) {
            setTimeout(() => {
                this.dealerHoleCardHidden = false;
                this.sounds.play('place3');
                this.evaluateRound();
            }, 800);
        }
    }

    hit() {
        if (this.state !== 'PLAYING') return;

        this.sounds.play('slide5');
        const card = this.deck.draw();
        this.playerCards.push(card);

        const pHand = this.calculateHand(this.playerCards);

        if (pHand.total > 21) {
            // Bust
            this.state = 'ROUND_OVER';
            this.dealerHoleCardHidden = false;
            this.sounds.play('place3');
            this.evaluateRound();
        } else if (pHand.total === 21) {
            this.stand();
        } else if (this.playerCards.length === 5) {
            // 5-Card Charlie!
            this.state = 'ROUND_OVER';
            this.dealerHoleCardHidden = false;
            this.sounds.play('place3');
            this.evaluateRound();
        } else {
            this.updateUI();
        }
    }

    stand() {
        if (this.state !== 'PLAYING') return;

        this.state = 'DEALER_TURN';
        this.dealerHoleCardHidden = false;
        this.sounds.play('place3');
        this.updateUI();

        this.runDealerAI();
    }

    runDealerAI() {
        const dealerStep = () => {
            const dHand = this.calculateHand(this.dealerCards);

            if (dHand.total < 17) {
                this.sounds.play('slide6');
                setTimeout(() => {
                    this.dealerCards.push(this.deck.draw());
                    this.sounds.play('place1');
                    this.updateUI();
                    setTimeout(dealerStep, 650);
                }, 300);
            } else {
                this.state = 'ROUND_OVER';
                this.evaluateRound();
            }
        };

        setTimeout(dealerStep, 600);
    }

    doubleDown() {
        if (this.state !== 'PLAYING' || this.playerCards.length !== 2) return;

        const extraBet = this.currentBet;
        if (this.cash < extraBet) {
            alert('Not enough cash to double down!');
            return;
        }

        this.cash -= extraBet;
        this.tableStake *= 2;

        this.sounds.play('chip');
        this.sounds.play('slide5');
        this.playerCards.push(this.deck.draw());

        const pHand = this.calculateHand(this.playerCards);
        if (pHand.total > 21) {
            this.state = 'ROUND_OVER';
            this.dealerHoleCardHidden = false;
            this.sounds.play('place3');
            this.evaluateRound();
        } else {
            this.stand();
        }
    }

    surrender() {
        if (this.state !== 'PLAYING' || this.playerCards.length !== 2) return;

        this.state = 'ROUND_OVER';
        this.dealerHoleCardHidden = false;
        this.sounds.play('shove');

        const returnHalf = this.tableStake / 2;
        this.cash += returnHalf;
        this.sessionProfit -= returnHalf;

        this.losses++;
        this.historyMultipliers.push(0);

        this.mainAnnouncement = 'Surrendered';
        this.subAnnouncement = `Returned ${formatCurrency(returnHalf)}.`;
        this.announcementType = 'neutral';
        this.playerStatusText = `YOU ${this.calculateHand(this.playerCards).total} · SURRENDERED`;
        this.playerStatusType = 'lose';

        this.updateUI();
    }

    split() {
        if (this.playerCards.length === 2 && this.playerCards[0].rank === this.playerCards[1].rank) {
            alert('Split pair activated! (Continuing main hand)');
        }
    }

    evaluateRound() {
        const pHand = this.calculateHand(this.playerCards);
        const dHand = this.calculateHand(this.dealerCards);

        const playerBJ = (this.playerCards.length === 2 && pHand.total === 21);
        const dealerBJ = (this.dealerCards.length === 2 && dHand.total === 21);
        const fiveCardCharlie = (this.playerCards.length >= 5 && pHand.total <= 21);

        let payout = 0;
        let multiplier = 0;
        let isWin = false;
        let isPush = false;

        if (fiveCardCharlie) {
            isWin = true;
            multiplier = 2;
            payout = this.tableStake * 2;
            this.mainAnnouncement = '5-Card Charlie!';
            this.subAnnouncement = `You won ${formatCurrency(this.tableStake)}!`;
            this.playerStatusText = `YOU 5 CARDS · CHARLIE WIN`;
            this.announcementType = 'win';
            this.playerStatusType = 'win';
        } else if (pHand.total > 21) {
            isWin = false;
            multiplier = 0;
            this.mainAnnouncement = `Bust with ${pHand.total}!`;
            this.subAnnouncement = `You lost ${formatCurrency(this.tableStake)}.`;
            this.playerStatusText = `YOU ${pHand.total} · BUST`;
            this.announcementType = 'lose';
            this.playerStatusType = 'lose';
        } else if (playerBJ && !dealerBJ) {
            isWin = true;
            multiplier = 2.5;
            payout = this.tableStake * 2.5;
            this.mainAnnouncement = 'Blackjack!';
            this.subAnnouncement = `Blackjack pays 3:2! You won ${formatCurrency(this.tableStake * 1.5)}!`;
            this.playerStatusText = `YOU 21 · NATURAL BLACKJACK`;
            this.announcementType = 'win';
            this.playerStatusType = 'win';
        } else if (dealerBJ && !playerBJ) {
            isWin = false;
            multiplier = 0;
            this.mainAnnouncement = 'Dealer has blackjack.';
            this.subAnnouncement = `You lost ${formatCurrency(this.tableStake)}.`;
            this.playerStatusText = `YOU ${pHand.total} · DEALER BLACKJACK`;
            this.announcementType = 'lose';
            this.playerStatusType = 'lose';
        } else if (dHand.total > 21) {
            isWin = true;
            multiplier = 2;
            payout = this.tableStake * 2;
            this.mainAnnouncement = `Dealer busts with ${dHand.total}!`;
            this.subAnnouncement = `You won ${formatCurrency(this.tableStake)}!`;
            this.playerStatusText = `YOU ${pHand.total} · DEALER BUSTS`;
            this.announcementType = 'win';
            this.playerStatusType = 'win';
        } else if (pHand.total > dHand.total) {
            isWin = true;
            multiplier = 2;
            payout = this.tableStake * 2;
            this.mainAnnouncement = `${pHand.total} beats ${dHand.total}!`;
            this.subAnnouncement = `You won ${formatCurrency(this.tableStake)}!`;
            this.playerStatusText = `YOU ${pHand.total} · ${pHand.total} BEATS ${dHand.total}`;
            this.announcementType = 'win';
            this.playerStatusType = 'win';
        } else if (pHand.total === dHand.total) {
            isPush = true;
            multiplier = 1;
            payout = this.tableStake;
            this.mainAnnouncement = `Push (${pHand.total} = ${dHand.total})`;
            this.subAnnouncement = `Your bet was returned.`;
            this.playerStatusText = `YOU ${pHand.total} · PUSH`;
            this.announcementType = 'neutral';
            this.playerStatusType = 'normal';
        } else {
            isWin = false;
            multiplier = 0;
            this.mainAnnouncement = `Dealer wins with ${dHand.total}.`;
            this.subAnnouncement = `You lost ${formatCurrency(this.tableStake)}.`;
            this.playerStatusText = `YOU ${pHand.total} · DEALER WINS`;
            this.announcementType = 'lose';
            this.playerStatusType = 'lose';
        }

        // Apply payout directly to Cash
        if (payout > 0) {
            this.cash += payout;
        }

        // Session accounting
        if (isWin) {
            this.wins++;
            this.sessionProfit += (payout - this.tableStake);
            this.sounds.play('coins');
        } else if (isPush) {
            // Net profit unchanged
        } else {
            this.losses++;
            this.sessionProfit -= this.tableStake;
        }

        this.historyMultipliers.push(multiplier);
        if (this.historyMultipliers.length > 5) {
            this.historyMultipliers.shift();
        }

        // Quick double bet prompt
        this.dom.btnPromptDouble.textContent = `DOUBLE ${formatShortCurrency(this.lastBet * 2)}?`;
        this.dom.btnPromptDouble.style.display = 'block';

        this.updateUI();
    }

    // --- UI RENDERING ---
    updateUI() {
        // Balances
        this.dom.sidebarCashBadge.textContent = `CASH ${formatShortCurrency(this.cash)}`;
        this.dom.dispPlayerCash.textContent = formatCurrency(this.cash);

        // Session
        const profitPrefix = this.sessionProfit >= 0 ? '+' : '-';
        this.dom.sessionProfit.textContent = `${profitPrefix}${formatCurrency(Math.abs(this.sessionProfit))}`;
        this.dom.sessionProfit.className = `s-val ${this.sessionProfit >= 0 ? 'positive' : 'negative'}`;
        this.dom.sessionRecord.textContent = `${this.wins} / ${this.losses}`;

        // Multiplier streak history
        this.renderHistory();

        // Cards display
        this.renderCards();

        // Announcements
        this.dom.mainAnnouncement.textContent = this.mainAnnouncement;
        this.dom.mainAnnouncement.className = `announcement-main ${this.announcementType}`;
        this.dom.subAnnouncement.textContent = this.subAnnouncement;

        // Player label
        this.dom.playerStatusBadge.textContent = this.playerStatusText;
        this.dom.playerStatusBadge.className = `player-header-text ${this.playerStatusType}`;

        // Bottom Action Bar
        this.updateActionBar();
        this.updateBetDisplay();
    }

    renderHistory() {
        const count = this.historyMultipliers.length;
        let html = `<span class="history-label">LAST ${count}:</span>`;
        for (const m of this.historyMultipliers) {
            let cls = 'x0';
            let label = 'x0';
            if (m === 2.5) { cls = 'x25'; label = 'x2.5'; }
            else if (m === 2) { cls = 'x2'; label = 'x2'; }
            else if (m === 1) { cls = 'x1'; label = 'x1'; }
            html += `<span class="streak-item ${cls}">${label}</span>`;
        }
        this.dom.historyStreak.innerHTML = html;
    }

    renderCards() {
        // Dealer cards & score
        this.dom.dealerCards.innerHTML = '';
        if (this.dealerCards.length === 0) {
            this.dom.dealerScoreBadge.textContent = '';
        } else {
            this.dealerCards.forEach((c, idx) => {
                const img = document.createElement('img');
                img.className = 'card-view';
                if (idx === 1 && this.dealerHoleCardHidden) {
                    img.src = 'cards_dataset/card_back.png';
                } else {
                    img.src = c.image;
                }
                this.dom.dealerCards.appendChild(img);
            });

            if (this.dealerHoleCardHidden) {
                const firstCardVal = this.dealerCards[0].value;
                this.dom.dealerScoreBadge.textContent = `${firstCardVal} + ?`;
                this.dom.dealerScoreBadge.className = 'score-badge';
            } else {
                const dHand = this.calculateHand(this.dealerCards);
                this.dom.dealerScoreBadge.textContent = dHand.total;
                if (dHand.total > 21) {
                    this.dom.dealerScoreBadge.className = 'score-badge bust';
                } else {
                    this.dom.dealerScoreBadge.className = 'score-badge';
                }
            }
        }

        // Player cards & score
        this.dom.playerCards.innerHTML = '';
        if (this.playerCards.length === 0) {
            this.playerStatusText = 'YOU';
        } else {
            this.playerCards.forEach(c => {
                const img = document.createElement('img');
                img.className = 'card-view';
                img.src = c.image;
                this.dom.playerCards.appendChild(img);
            });

            if (this.state === 'PLAYING') {
                const pHand = this.calculateHand(this.playerCards);
                this.playerStatusText = `YOU ${pHand.total}`;
                this.dom.playerStatusBadge.textContent = this.playerStatusText;
            }
        }
    }

    updateActionBar() {
        const group = this.dom.mainActionsGroup;
        group.innerHTML = '';

        if (this.state === 'BETTING') {
            const btnDeal = document.createElement('button');
            btnDeal.className = 'btn-deal-action btn-gold';
            if (this.currentBet > 0 && this.cash >= this.currentBet) {
                btnDeal.classList.add('enabled');
            } else {
                btnDeal.disabled = true;
            }
            btnDeal.textContent = 'DEAL';
            btnDeal.onclick = () => this.dealRound();

            group.appendChild(btnDeal);

        } else if (this.state === 'PLAYING') {
            const btnHit = document.createElement('button');
            btnHit.className = 'btn-ingame gold';
            btnHit.textContent = 'HIT';
            btnHit.onclick = () => this.hit();

            const btnStand = document.createElement('button');
            btnStand.className = 'btn-ingame gold';
            btnStand.textContent = 'STAND';
            btnStand.onclick = () => this.stand();

            const btnDouble = document.createElement('button');
            const canDouble = (this.playerCards.length === 2 && this.cash >= this.currentBet);
            btnDouble.className = `btn-ingame ${canDouble ? 'dark active' : 'dark'}`;
            btnDouble.textContent = 'DOUBLE';
            btnDouble.disabled = !canDouble;
            btnDouble.onclick = () => this.doubleDown();

            const btnSplit = document.createElement('button');
            const canSplit = (this.playerCards.length === 2 && this.playerCards[0].rank === this.playerCards[1].rank);
            btnSplit.className = `btn-ingame ${canSplit ? 'dark active' : 'dark'}`;
            btnSplit.textContent = 'SPLIT';
            btnSplit.disabled = !canSplit;
            btnSplit.onclick = () => this.split();

            const btnSurrender = document.createElement('button');
            const canSurrender = (this.playerCards.length === 2);
            btnSurrender.className = `btn-ingame ${canSurrender ? 'gold' : 'dark'}`;
            btnSurrender.textContent = 'SURRENDER';
            btnSurrender.disabled = !canSurrender;
            btnSurrender.onclick = () => this.surrender();

            group.appendChild(btnHit);
            group.appendChild(btnStand);
            group.appendChild(btnDouble);
            group.appendChild(btnSplit);
            group.appendChild(btnSurrender);

        } else if (this.state === 'ROUND_OVER') {
            const btnDealAgain = document.createElement('button');
            btnDealAgain.className = 'btn-deal-action btn-gold';
            btnDealAgain.textContent = 'DEAL AGAIN';
            btnDealAgain.onclick = () => this.dealRound();

            group.appendChild(btnDealAgain);
        }
    }
}

// Start engine on DOM ready
document.addEventListener('DOMContentLoaded', () => {
    window.gameEngine = new BlackjackEngine();
});
