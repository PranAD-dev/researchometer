export interface SamplePaper {
  id: string;
  title: string;
  authors: string;
  blurb: string;
  body: string;
  /** Terms a reader is likely to look up — pre-highlighted and click-to-explain. */
  terms: string[];
}

/**
 * Built-in popular papers for one-click reading. Each body contains the paper's
 * real abstract plus a paraphrased overview (highlightable jargon) and a real
 * reference list (so background citation summaries have something to work on).
 */
export const POPULAR_PAPERS: SamplePaper[] = [
  {
    id: "attention-is-all-you-need",
    title: "Attention Is All You Need",
    authors: "Vaswani et al. · 2017 · arXiv:1706.03762",
    blurb: "The Transformer — the most-cited paper of modern deep learning.",
    terms: [
      "scaled dot-product attention",
      "multi-head attention",
      "positional encoding",
      "attention mechanism",
      "layer normalization",
      "residual connection",
      "label smoothing",
      "encoder-decoder",
      "feed-forward",
      "beam search",
      "Transformer",
      "recurrence",
      "convolutions",
      "softmax",
      "perplexity",
      "dropout",
      "BLEU",
    ],
    body: `Attention Is All You Need

Abstract
The dominant sequence transduction models are based on complex recurrent or convolutional neural networks that include an encoder and a decoder. The best performing models also connect the encoder and decoder through an attention mechanism. We propose a new simple network architecture, the Transformer, based solely on attention mechanisms, dispensing with recurrence and convolutions entirely. Experiments on two machine translation tasks show these models to be superior in quality while being more parallelizable and requiring significantly less time to train. Our model achieves 28.4 BLEU on the WMT 2014 English-to-German translation task, improving over the existing best results, including ensembles, by over 2 BLEU. On the WMT 2014 English-to-French translation task, our model establishes a new single-model state-of-the-art BLEU score of 41.8 after training for 3.5 days on eight GPUs, a small fraction of the training costs of the best models from the literature.

Model Architecture (overview)
The Transformer keeps the familiar encoder-decoder structure but builds each stack entirely from attention and position-wise feed-forward layers. The core operation is scaled dot-product attention: queries and keys of dimension d_k are compared with a dot product, divided by the square root of d_k, and passed through a softmax to produce weights over the values. Rather than performing a single attention function, the model uses multi-head attention, projecting the inputs into several subspaces so that different heads can attend to different kinds of relationships in parallel.

Because the architecture contains no recurrence, order information is injected through a positional encoding added to the input embeddings. Each sub-layer is wrapped in a residual connection followed by layer normalization, and the decoder additionally masks future positions so that predictions depend only on known outputs. The authors regularize with dropout and label smoothing, and decode with beam search. The result trains far faster than recurrent baselines while reaching a lower perplexity and higher BLEU, and it has since become the backbone of nearly every large language model.

References
[1] Dzmitry Bahdanau, Kyunghyun Cho, and Yoshua Bengio, "Neural machine translation by jointly learning to align and translate", ICLR, 2015.
[2] Kyunghyun Cho, Bart van Merrienboer, Caglar Gulcehre et al., "Learning phrase representations using RNN encoder-decoder for statistical machine translation", EMNLP, 2014.
[3] Sepp Hochreiter and Jurgen Schmidhuber, "Long short-term memory", Neural Computation, 1997.
[4] Diederik P. Kingma and Jimmy Ba, "Adam: A method for stochastic optimization", ICLR, 2015, arXiv:1412.6980.
[5] Yonghui Wu, Mike Schuster, Zhifeng Chen et al., "Google's neural machine translation system: bridging the gap between human and machine translation", 2016, arXiv:1609.08144.
[6] Rico Sennrich, Barry Haddow, and Alexandra Birch, "Neural machine translation of rare words with subword units", ACL, 2016.
`,
  },
];
