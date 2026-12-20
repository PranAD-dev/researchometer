export const SAMPLE_PAPER = `Attention Mechanisms for Sequence Modeling: A Short Primer

Recurrent models process a sequence token by token, which makes long-range
dependencies hard to learn and difficult to parallelize. The self-attention
mechanism removes this bottleneck: every position attends to every other
position directly, and the resulting weights are produced by a softmax over
scaled dot products between query and key vectors. Because attention is
permutation-invariant, a positional encoding is added to the input embeddings so
the model retains word order.

In practice the model uses multi-head attention, running several attention
operations in parallel and concatenating their outputs, which lets different
heads specialize on different kinds of relationships. Stacking these layers
yields the Transformer. On language-modeling benchmarks the architecture reaches
a lower perplexity than recurrent baselines while training substantially faster,
and it has since become the backbone of most large language models.

References
[1] A. Vaswani, N. Shazeer, N. Parmar et al., "Attention is all you need", 2017, arXiv:1706.03762.
[2] J. Devlin, M. Chang, K. Lee, K. Toutanova, "BERT: Pre-training of deep bidirectional transformers for language understanding", 2019.
[3] T. Mikolov, K. Chen, G. Corrado, J. Dean, "Efficient estimation of word representations in vector space", 2013, arXiv:1301.3781.
`;
