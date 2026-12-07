// Section 1: the opening. The title is already on screen in frame 0, then clears for the first picture.
{
  scene(0, 0, t => {
    // the title card holds through the first sentence and fades as the second begins
    const title = 1 - seg(t, ce('1.1') - 0.2, ce('1.1') + 0.5);
    paperCard(title);

    // TODO the first picture. Time every reveal from the narration:
    //   cs('1.2')            when sentence 2 of line 1 starts
    //   cw('1.2', 'word')    when that word is spoken
    //   at('1.2', 0.5)       halfway through the sentence
    // const a = appear(t, cs('1.2') - 0.3);
    // note('a short label, not the spoken sentence', 960, 900, a, { align: 'center' });
  });
}
