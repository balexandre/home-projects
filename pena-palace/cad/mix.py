"""Turn filament slot 9 of a Bambu project settings file into a mix of 2 (yellow) and 8 (green). Args: in.json out.json
Whole layers alternate: the sub-layer option would cut the 0.12 mm layers into 0.06 mm, under the 0.08 mm minimum."""
import json,sys
j=json.load(open(sys.argv[1],encoding='utf-8'));n=len(j['filament_colour']);assert n==9,n
j.update({'filament_is_mixed':['0']*8+['1'],'filament_mixed_components':['']*8+['2,8'],'filament_mixed_sublayer_ratios':['']*8+['0.5,0.5'],
 'filament_mixed_gradient':['0']*9,'filament_mixed_gradient_range':['']*9,'filament_mixed_gradient_curve':['']*9,'filament_mixed_gradient_per_part':['0']*9,'enable_mixed_color_sublayer':'0'})
json.dump(j,open(sys.argv[2],'w',encoding='utf-8'),indent=1,ensure_ascii=False)
