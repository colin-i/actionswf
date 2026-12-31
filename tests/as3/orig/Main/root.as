/*3
m ../a.jpg My_BitmapData
c no dbl at haxe but still can do @:bitmap('a.jpg', 'mask.png') for jpeg+alphaChannel, more at tmp

a Main*/
	function main(){//3 x
		//3g

		var texture=flash.display.BitmapData.loadBitmap('My_BitmapData');
		createEmptyMovieClip('text',getNextHighestDepth());//3  V flash.display.Shape

		//lineTo simplu
		text.lineStyle(1, 0);
		text.moveTo(0, 0);
		text.lineTo(10, 20);

		//lineTo cu expresii, ca în ep25b
		var lx=10;
		var ly=20;
		text.lineTo(lx-1, ly);

		//curveTo și clear
		text.curveTo(30, 0, 20, 10);
		text.clear();

		var matrix=new flash.geom.Matrix();
		text.beginBitmapFill(texture,matrix,true);
		text.lineTo(120, 0);text.lineTo(120, 80);text.lineTo(0, 80);
		text.endFill();

		attachMovie('MyClip','shape' ,getNextHighestDepth());
		shape._x = (Stage.width - 100) / 2;
		shape._y = (Stage.height - 100) / 2;

		//more tests
		var a=1;
		attachMovie('MyClip2','shape2' ,getNextHighestDepth());shape2.b=a;shape2.c=a;
		trace("shape2 b is this: "+shape2.b);
		shape2['d']=a;
		trace("shape2 d is this: "+shape2['d']);
		//3n
		Loader();
		//oTEXT, haxe will not recognize f inside it's own body if also var f=function..., and sometimes compiles ok, moving on another place is not, add gDynamic or add e
		var f;// gDynamic
		f=function(){//3e
			trace('mouse move ok');
			onMouseMove=undefined;//3_f
		}
		onMouseMove=f;

		Loader();
		if(a)
			trace("okkkkkkkkkkkkkkk");
		var b=0;
		if(!b)
			trace("okkkkkkkkkkkkkkk2");
		var arcon=new Array(1,2);
		var arcon=new Array(1,2,true);//3_Dynamic
		//m
		flash.display.BitmapData.loadBitmap('My_BitmapData');//3 _arcon
		/*3^
		//dual mode
		trace('dual mode here is visible only on as3');
		*/
		//3^trace('dual mode here is visible only on as3');
		createEmptyMovieClip('solved_w'+1 ,getNextHighestDepth());

		//postpone tests
		var c=new Object();//3_ flash.display.Sprite
		createEmptyMovieClip('qwer' ,getNextHighestDepth());//3_flash.display.Sprite
		attachMovie('strangetest','shape3' ,getNextHighestDepth());//3_flash.display.Sprite

		//[]
		trace(this['shape']);
		var col;//3gflash.display.DisplayObject
		col=this;
		col['shape']._x=0;
		var esd=this['shape2'];
		//3dqwer esd
		//attach undefined
		attachMovie('flash.display.Shape',undefined,getNextHighestDepth());
		//key
		var k=Key.ENTER;
		k=Key.DELETEKEY;
		k=Key.PGDN+Key.PGUP+Key.CAPSLOCK;

		//F
		var ord=ord('q');

		//on
		onMouseDown=function(){
			trace('this is from on mouse down');
		}//3 );
		onMouseUp=function(){
			trace('this is from on mouse up');
		}//3);
		//on call
		onRollOut();

		//v
		var zz=variable;
		//z
		var so_keys=SharedObject.getLocal('keys');

		//U
		so_keys.data['x']=1;
		var err=new flash.errors.Error('test');
		err['test']=1;

		//se
		createEmptyMovieClip('se_mc',getNextHighestDepth());
		var se_sel;
		se_mc.onRelease=function(){//3o+e
			this.x=0;//3se
			se_sel=this;//3se
		}//3);

		//sg
		function sg_kd(){
			var code=Key.getCode();
		}
		onKeyDown=sg_kd;

		//r offset
		text.moveTo(10,20);
		text.lineTo(50,20);text.lineTo(50,60);text.lineTo(10,60);

		//3!!as2 only
		trace('only in as2');//3!!
		trace('only in as2, one line');//3!
	}
//3}
function Loader(){//3f
trace('the loader is working');
}
//3}
/*more tests
//3d text stage
//3d shape @
//3i a.b.c
//3f s
//3f p
//3v shape Shape
//3w shape Shape

useHandCursor=_x;//3 b+s
useHandCursor=x;//3
this['a']=_x;//3 d+s
this['a']=_x;//3
function ()()//3 e+e
()//3
function dollar$_isok_at_as2(){//3 f+e
function new//3
function newq//3
var ord_=ord('q');//3 F+s
var ord_=ord('q');//3
var _a;//3 gArray+s
function g_arg( b, mc ){//3gDynamic 2
function g_arg( b, mc ){//3gArray 2
_alpha=_x;//3 h+s
_alpha=x;//3
	z.getChildByName('a')._x//3 i+s
	z.getChildByName('a')._x//3
_leftPart='type';//3 j+s
='type';//3
(_)//3k+s
(a)//3
begin(a);_x//3 l q+s
name.endFill();//3
	var texture=flash.display.BitmapData._loadBitmap('My_BitmapData');//3 m+s
	loadBitmap(q)//3
L_oader();//3 n+s
Loader;//3
setNewTextFormat(_q)//3N+s
setNewTextFormat(q)//3
p.onEnterFrame=_fune;//3 o+s
onEnterFrame=q;//3
p_ponKeyDown=undefined;//3O sta f+s
onKeyDown=w;//3O
	q._w.removeMovieClip();//3q+s
removeMovieClip//3
_//3 p+s
var _z=new Object(//3 pq+s
line(_width,_y);line(_width,_height);line(_x,_height);//3 r q+s
lineTo(width,y);lineTo(width,height);lineTo(x,height);//3
 _a[b]=c;//3 R+s
_x()//3 s+e
this._y()//3 s_t+e
this._x//3
(this,self,this,variable,this)(this)(getNextHighestDepth()){//3 S+S
(self,,self,,self)(self){//3
create('q',n,_x,_ythis,_width,_height);//3 t+ss
var a=createTextField('label'+2,1,1,16,120,48);//3 t
createTextField('label',1,0,16, 120, 48);//3
a.createTextField('b',1,1,16,120,48);//3 T
_q=new Array(q,w,2);//3 u+s
_q=new Array(q,w,2);//3 u13 14+s
a da da_//3 U+s
q=new Array(q,w,2);//3
attachMovie('q','_p',d);//3 v+s
create('_p',d);//3 V+s
create('_p'+1,d);//3 W+s
attachMovie('name','q',getNextHighest);//3
create('q',d);//3 v flash.display.DisplayObjectContainer
create('q',d);//3 V flash
w.attachMovie('q','_p',d);//3 V
var q=attachMovie('name','q'+2,getNext);//3w
create('q'+1,d);//3 w
create('q'+1,d);//3 w flash
var a=create('q'+1,d);//3W
a=create('q'+1,d);//3W
a=z.create('q'+1,d);//3W
var a=attachMovie('w','q'+1,d);//3W
a=attachMovie('w','q'+1,d);//3W
a=z.attachMovie('w','q'+1,d);//3W
w.attachMovie('q','_p'+1,d);//3 W flash
_//3 x+s
abc_//3yb c+s
_qtyty//3z wer ty+s
*/
/*3
c is_dual_mode_off
*/
main();
