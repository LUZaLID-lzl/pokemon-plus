import {balance} from './balance-config.mjs?v=fishcoins3';
// Input is the original base plus precision bonus; apply daily rounding first.
export const fishingReward=(raw,today=0)=>(today>=15?Math.max(1,Math.floor(raw/5)):raw)*balance.fishing.coinMultiplier;
export const fishingBase=fish=>Math.max(2,Math.floor(fish.coins/6));
