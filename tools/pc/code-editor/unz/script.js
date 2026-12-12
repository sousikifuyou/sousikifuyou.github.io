// ボタンを押すと回数を表示します（console.log は下の「コンソール」に出ます）
let count = 0;
const out = document.getElementById('out');

document.getElementById('btn').addEventListener('click', () => {
  count++;
  out.textContent = `${count} 回クリックしました`;
  console.log('クリック', { count });
});
