import json,sys
d=json.load(open(sys.argv[1]))
T,R,B,P,C='tree','rendering','behaviour','pattern','content'
basis={
'1.1.1':([T,C],'an alternative exists (tree); that it is equivalent (content)'),
'1.2.1':([T,C],'an alternative exists; that it is accurate'),
'1.2.2':([T,C],'captions exist; that they are accurate'),
'1.2.3':([T,C],'description or alternative exists; that it is adequate'),
'1.2.4':([T,C],'live captions exist; that they are accurate'),
'1.2.5':([T,C],'audio description exists; that it is adequate'),
'1.3.1':([T,R,C],'what presentation conveys is also in the tree: a rendering-versus-tree comparison'),
'1.3.2':([T,C],'tree order; that the order is meaningful'),
'1.3.3':([C],'instructions do not rely on shape, size, location or sound alone'),
'1.3.4':([R],'renders in both orientations'),
'1.3.5':([T,P],'autocomplete tokens present; the right token chosen once per field pattern'),
'1.4.1':([R,P],'colour is not the only visual means'),
'1.4.2':([B],'audio over 3 seconds can be paused or controlled'),
'1.4.3':([R],'contrast ratio 4.5:1, 3:1 for large text'),
'1.4.4':([R],'text resizes to 200% without loss'),
'1.4.5':([C],'is this image text?'),
'1.4.10':([R],'reflow at 320 CSS pixels'),
'1.4.11':([R,P],'3:1 for components and graphics that are required to understand'),
'1.4.12':([R],'no loss with the given spacing values'),
'1.4.13':([B],'dismissible, hoverable, persistent'),
'2.1.1':([B],'all functionality from a keyboard interface'),
'2.1.2':([B],'focus can always leave'),
'2.1.4':([B],'single-key shortcuts can be turned off or remapped'),
'2.2.1':([B],'time limits adjustable'),
'2.2.2':([B],'moving content can be paused'),
'2.3.1':([R],'flash thresholds over rendered frames'),
'2.4.1':([T],'a mechanism to skip repeated blocks'),
'2.4.2':([T,C],'a title exists; that it describes topic or purpose'),
'2.4.3':([B,P],'focus order preserves meaning and operability'),
'2.4.4':([T,C],'link text plus programmatic context; that it gives the purpose'),
'2.4.5':([P],'more than one way to find a page: a site-level design decision'),
'2.4.6':([C],'headings and labels describe topic or purpose'),
'2.4.7':([R,B],'a visible focus indicator'),
'2.4.11':([R,B],'focused component not entirely hidden'),
'2.4.13':([R],'focus indicator area and contrast'),
'2.5.1':([B],'path gestures have a single-pointer alternative'),
'2.5.2':([B],'activation on the up-event, or abort/undo'),
'2.5.3':([T,R],'visible label text is contained in the name: decidable'),
'2.5.4':([B],'motion actuation has an alternative and can be disabled'),
'2.5.7':([B],'dragging has a single-pointer alternative'),
'2.5.8':([R],'targets at least 24 by 24 CSS pixels, or spaced'),
'3.1.1':([T,C],'lang is set; that it is the right language'),
'3.2.1':([B],'focus does not change context'),
'3.2.2':([B],'input does not change context unexpectedly'),
'3.2.3':([T],'repeated navigation in the same relative order across a set of pages'),
'3.2.4':([P],'same function, same identification'),
'3.2.6':([T],'help in the same relative order across a set of pages'),
'3.3.1':([B,C],'errors detected and described in text'),
'3.3.2':([T,C],'labels or instructions present; that they suffice'),
'3.3.3':([B,C],'suggestions given when known'),
'3.3.4':([B,P],'reversible, checked or confirmed: a design decision per process'),
'3.3.7':([B],'previously entered information auto-populated or selectable'),
'3.3.8':([B,P],'no cognitive function test, or an alternative or mechanism'),
'4.1.2':([T],'name, role, states and values exposed'),
'4.1.3':([T,B],'status messages exposed without focus'),
'1.2.6':([T,C],'sign language interpretation exists; that it is adequate'),
'1.2.7':([T,C],'extended audio description exists; that it is adequate'),
'1.2.8':([T,C],'a media alternative exists; that it is complete'),
'1.2.9':([T,C],'a live audio alternative exists; that it is equivalent'),
'1.3.6':([T,P],'purpose of components, icons and regions exposed'),
'1.4.6':([R],'contrast ratio 7:1, 4.5:1 for large text'),
'1.4.7':([R],'background audio 20 dB below speech'),
'1.4.8':([R,B],'visual presentation options'),
'1.4.9':([C],'is this image text?'),
'2.1.3':([B],'all functionality from a keyboard, no exception'),
'2.2.3':([B],'no timing'),
'2.2.4':([B],'interruptions can be postponed or suppressed'),
'2.2.5':([B],'re-authenticating keeps data'),
'2.2.6':([B,C],'users warned about data-loss timeouts'),
'2.3.2':([R],'no flashes more than three times a second'),
'2.3.3':([B],'interaction-triggered motion can be disabled'),
'2.4.8':([P],'location within a set of pages is available'),
'2.4.9':([T,C],'link text alone gives the purpose'),
'2.4.10':([C],'section headings organise the content'),
'2.4.12':([R,B],'focused component not hidden at all'),
'2.5.5':([R],'targets at least 44 by 44 CSS pixels'),
'2.5.6':([B],'input modalities not restricted'),
'3.1.2':([T,C],'lang set on parts; that it is right'),
'3.1.3':([C],'unusual words defined'),
'3.1.4':([C],'abbreviations expanded'),
'3.1.5':([C,'empirical'],'reading level, or a simpler version'),
'3.1.6':([C],'pronunciation available where meaning depends on it'),
'3.2.5':([B],'changes of context only on request'),
'3.3.5':([P],'context-sensitive help'),
'3.3.6':([B,P],'reversible, checked or confirmed, for all submissions'),
'3.3.9':([B,P],'no cognitive function test, enhanced'),
'4.1.1':([],'obsolete and removed in WCAG 2.2'),
}

M={'tree':'.deterministic .tree','rendering':'.deterministic .rendering','behaviour':'.deterministic .behaviour',
   'pattern':'.semantic .component','content':'.semantic .instance','empirical':'.empirical'}
scs=[x for x in d['structure'] if x['kind']=='sc']
assert {x['num'] for x in scs}==set(basis)
rows=[]
for x in scs:
    b,why=basis[x['num']]
    rows.append(f"  | «{x['id']}» => [{', '.join(M[m] for m in b)}]\n      -- {x['num']} {x['title']}: {why}")
body="\n".join(rows)
inforce=[x for x in scs if x['level']]
det=[x for x in inforce if all(m in ('tree','rendering','behaviour') for m in basis[x['num']][0])]
comp=[x for x in inforce if 'pattern' in basis[x['num']][0] and 'content' not in basis[x['num']][0]]
inst=[x for x in inforce if 'content' in basis[x['num']][0]]
emp=[x for x in inforce if 'empirical' in basis[x['num']][0]]
tree=[x for x in inforce if set(basis[x['num']][0])=={'tree'}]
print(len(det),len(comp),len(inst),len(emp),len(tree),file=sys.stderr)
open(sys.argv[2],'w').write(open(sys.argv[3]).read().replace('@@BODY@@',body)
  .replace('@@DET@@',str(len(det))).replace('@@COMP@@',str(len(comp))).replace('@@INST@@',str(len(inst)))
  .replace('@@EMP@@',str(len(emp))).replace('@@TREE@@',str(len(tree))))
